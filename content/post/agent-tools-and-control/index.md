---
slug: agent-tools-and-control
title: "코딩 에이전트에서 모델 밖에 두는 것들"
date: 2026-06-23
description: "실행 환경, 도구 호출, 출력 검사와 비용을 분리하면 모델을 바꿀 때 무엇을 다시 검증할지 드러납니다."
categories: [Software]
tags: [개발 노트]
---

에이전트에게 “사진 파일 40개의 이름을 촬영 날짜 순으로 정리해 줘”라고 맡겼다고 합시다. 모델이 도구 호출을 선택한 뒤 응답이 끊겼습니다. 화면에는 실패라고 뜨지만 이미 17개의 파일명이 바뀌었을 수 있습니다. 같은 요청을 한 번 더 보내도 될까요? 이 질문의 답은 모델의 설명보다 파일 작업을 실행한 쪽에 있습니다.

## 제안과 실행 사이에 남길 기록

먼저 읽기 도구로 파일 목록을 얻고, 모델에는 바꿀 이름의 대응표를 제안하게 합니다. 대응표에 원래 경로, 새 경로, 원본의 지문을 담아 한 번 확정합니다. 이 단계에서 같은 새 경로를 둘 이상이 요구하면 실제 파일에 손대기 전에 충돌을 알려 줍니다. 예시에서는 목적지 덮어쓰기를 허용하지 않고, 이름만 바꾸므로 파일 내용의 지문은 같아야 합니다.

|다시 실행할 때 발견한 상태|실행기가 할 일|
|---|---|
|원본이 기대한 지문으로 남아 있고 목적지는 비어 있음|기존 파일을 덮어쓰지 않는 이름 변경을 시도하고 결과를 기록|
|원본이 사라졌고 기대한 지문의 목적지가 있음|이 작업만 두 경로를 바꿀 수 있다는 전제 아래 완료로 복구|
|두 경로가 모두 존재하거나 모두 사라짐, 또는 지문 불일치|그 항목에서 멈추고 충돌한 두 경로를 보고|

왜 지문까지 필요할까요? 첫 실행이 멈춘 사이 같은 이름의 사진을 다른 사람이 넣었을 수 있기 때문입니다. 확인 뒤에 파일을 바꾸는 짧은 틈에도 다른 프로세스가 쓸 수 있다면 단순한 사전 검사만으로는 부족합니다. 이 예에서는 전용 작업 폴더와 단일 실행기를 씁니다. 공동 폴더라면 다른 쓰기와 충돌하지 않도록 원자적인 변경 방식과 별도의 소유권 확인이 필요합니다.

![MCP Inspector의 Tools 탭. echo 도구에 ping을 전달해 Echo: ping을 받았으며 History에 tools/list 다음 tools/call이 보인다.](/img/development-notes/mcp-inspector-echo.png)

*공식 MCP Inspector의 시연 화면입니다. 가운데 목록은 호출할 수 있는 도구를, 오른쪽은 실제로 입력한 `ping`과 반환된 `Echo: ping`을 보여 줍니다. 아래 History에서는 목록 조회와 호출 순서도 확인할 수 있습니다. 파일 작업에서도 같은 순서로 요청과 반환을 추적할 수 있지만, 디스크에 남은 결과는 파일을 다시 읽어 확인해야 합니다. [공식 README의 시연](https://github.com/modelcontextprotocol/inspector/blob/0.16.0/README.md) · [MIT 라이선스](/img/development-notes/mcp-inspector-MIT.txt)*

## 컨테이너가 감춰 주지 않는 것

모델이 폴더를 열어 보는 동안에는 원본을 읽기 전용으로 마운트할 수 있습니다. 결과를 보여 주는 데는 이름 대응표를 쓸 작은 출력 폴더만 있으면 됩니다. 실제 변경 단계에서 필요한 쓰기 권한은 실행기에만 줍니다. 컨테이너에 원본 디렉터리를 쓰기 가능하게 마운트하면 컨테이너 안에서 한 변경은 호스트의 그 디렉터리에도 반영됩니다. [Docker의 바인드 마운트](https://docs.docker.com/engine/storage/bind-mounts/)

이 구조에서는 모델을 교체해도 충돌 정책은 그대로 시험할 수 있습니다. 새 모델이 좋은 파일명을 더 잘 제안하는지는 사람이 대응표를 보고 평가합니다. 같은 경로를 두 번 써도 되는지, 실패를 복구할 수 있는지는 실행기가 책임집니다.

검토 절차 둘을 구별하면 새 모델을 도입할 때 무엇을 다시 측정할지도 보입니다. 이름 제안 뒤에 둔 두 번째 모델이 중복 이름을 찾아주는지는 사본에서 그 단계를 켰을 때와 껐을 때 비교할 수 있습니다. 반면 파일 보존은 실행기의 약속이므로 같은 실험에서도 충돌 거부와 마지막 지문 검사를 항상 돌립니다. 로컬 모델을 시험한다면 첫 이름을 제안하기까지의 시간과 40행 대응표가 완성되는 시간도 각각 기록합니다. 앞의 몇 줄이 빨리 보이는 것과 전체 계획을 정해진 시간 안에 검토할 수 있는 것은 다른 작업 조건입니다.

## 17번째 파일 다음에서 멈춰 보기

사본으로 검증할 때는 17번째 이름 변경 직후, 완료 기록을 쓰기 전에 중단시킵니다. 다시 실행했을 때 앞의 17개는 기존 결과와 일치하고 나머지 23개만 이동해야 합니다. 마지막에 원본 지문 40개와 최종 파일 지문 40개를 대조합니다. 파일 개수만 세면 서로 다른 파일 하나를 같은 내용으로 덮어쓴 경우를 놓칠 수 있어 중복 횟수까지 비교합니다.

![17번까지 변경된 파일과 16번까지 남은 완료 기록의 차이](/img/development-notes/resume-rename.webp)

*17번을 다시 실행하기 전에 디스크와 기록이 어긋난 이유를 확인합니다. 이 예에서는 파일 지문이 이미 수행한 변경을 판별하는 단서입니다.*

Fareed Khan의 교육용 구현에서는 모델의 도구 요청과 실행기가 돌려준 결과를 같은 호출 ID로 잇습니다. 사진 예시에서도 17번에 대해 ‘변경 요청을 받음’까지만 기록됐다면 그 행만 보고 성공이나 실패를 단정할 수 없습니다. 재시작 후 두 경로와 지문을 읽어 확인한 결과를 같은 요청에 연결합니다. 이렇게 남긴 실행 기록은 중단 지점을 찾는 데 쓰고, 사용자가 부탁한 촬영일 순서인지와 원본 40장이 보존됐는지는 완성된 파일 목록으로 따로 평가합니다.

## 더 읽기

도구 호출과 실행 결과가 오가는 순서는 [도구 실행 루프를 만드는 과정 · 저자 공유 전문](https://levelup.gitconnected.com/building-claude-code-with-harness-engineering-d2e8c0da85f0)에서, 컨테이너에 맡길 파일 작업과 도구 연결 비용은 [컨테이너 안에서 코드 수정](https://levelup.gitconnected.com/stop-babysitting-claude-code-get-work-done-10x-faster-with-code-container-fcd515381751), [MCP 계층의 비용 · 공개 부분](https://uxplanet.org/mcp-is-dead-cf16b667ba6d)에서 살펴볼 수 있습니다. 세션마다 필요한 공통 설정을 다룬 글은 [코딩 세션에 남길 공통 설정 · 공개 부분](https://levelup.gitconnected.com/claude-code-best-practices-12-patterns-agentic-engineers-use-65264e3eb919)입니다.

보조 검토 단계를 껐을 때 품질이 달라지는지 보는 방법은 [에이전트 실행 환경 설계 · 저자 공유 전문](https://ai.gopubby.com/harness-engineering-what-every-ai-engineer-needs-to-know-in-2026-0ab649e5686a)에서, 모델을 교체한 뒤에도 팀이 맡아야 할 평가 기준은 [모델 변경과 실행 환경의 책임 · 저자 공유 전문](https://medium.com/data-science-collective/what-anthropic-didnt-say-about-opus-4-8-it-s-anthropic-absorbing-your-harness-6d4ea10bf66d)에서 다룹니다. 로컬 장치에서 응답 지연을 재는 예시는 [로컬 코딩 모델을 고르는 조건 · 저자 공유 전문](https://medium.com/data-science-collective/what-is-the-best-local-llm-for-coding-in-2026-8dab3619ff89)에 있습니다. 실행기와 개발 도구를 비교할 때는 [로컬 모델 실행기 비교 · 공개 부분](https://blog.gopenai.com/why-you-should-completely-avoid-ollama-in-2026-6135d9e8591e), [에이전트 기반 코드 개발의 검증](https://ai.plainenglish.io/vibe-coding-is-dead-heres-what-replaced-it-aa7d2889b05a), [새로운 개발 도구 목록 · 공개 부분](https://medium.com/lets-code-future/top-5-emerging-dev-tools-to-watch-in-2026-2f2607e8f6b9)도 참고할 수 있습니다.
