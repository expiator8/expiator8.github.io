---
slug: claude-code-skills-and-hooks
title: "코딩 도우미에 반복 작업을 맡기는 세 가지 위치"
date: 2026-04-16
description: "재사용할 지침, 특정 시점의 검사, 세션 사이에 전달할 기록을 구분합니다."
categories: [Software]
tags: [개발 노트]
---

릴리스 노트를 쓸 때마다 “변경 항목은 이용자가 겪는 차이부터 써 주세요. 내부 티켓 주소는 빼 주세요”라고 말하고 있다면, 이 두 부탁을 같은 방식으로 저장해야 할까요? 첫 번째는 문장을 쓰는 방법이고 두 번째는 결과물에서 기계적으로 발견할 수 있는 오류입니다. 실패하는 방식이 달라 둘을 확인할 위치도 달라집니다.

## 한 번의 릴리스에서 역할을 나눠 보기

예시 입력은 ‘검색 결과가 없는 경우 빈 화면을 고쳤다’는 변경입니다. 사용자가 읽을 결과는 “검색 결과가 없으면 검색어를 바꾸라는 안내가 표시됩니다”입니다. 프로젝트가 매일 쓰는 용어, 이 문장을 만드는 순서, 만들어진 파일의 검사를 나눠 봅니다.

|필요한 것|둘 위치|이번 예에서 확인할 결과|
|---|---|---|
|모든 작업에 쓰는 공통 정보|프로젝트의 CLAUDE.md|릴리스 파일 위치와 평소 사용하는 제품 용어를 찾을 수 있음|
|릴리스 때만 필요한 절차|이름을 정한 스킬의 SKILL.md|이전 태그와 이번 변경을 읽고 이용자에게 보이는 문장을 작성|
|파일을 편집한 뒤 돌릴 검사|해당 편집 도구와 연결한 훅|릴리스 파일에 내부 티켓 주소가 들어 있으면 문제를 알림|

스킬은 꺼내 쓰는 작업 설명입니다. 팀이 “사용자가 다음에 할 수 있는 일을 한 문장으로 적는다”는 예시를 보관하면 다음 작성자가 그 형식을 재사용할 수 있습니다. 프로젝트 지침은 매 작업에 필요한 정보만 유지하는 편이 좋습니다. 릴리스 한 번에만 쓰는 긴 초안까지 거기에 쌓으면 평범한 코드 수정에도 관계없는 내용이 따라옵니다. [Claude Code의 프로젝트 기억](https://code.claude.com/docs/en/memory)

## 훅이 실행됐다는 사실과 통과했다는 사실

검사기를 먼저 독립 명령으로 생각하면 실패 조건을 분명히 할 수 있습니다. 입력은 이번에 바뀐 문서 경로, 출력은 해당 줄 번호와 지울 링크입니다. 공개 문서에 내부 링크를 넣은 사본과 뺀 사본을 각각 줍니다. 같은 파일을 두 번 검사해도 문구를 수정하거나 링크를 지워 버리지 않고 같은 진단만 내야 합니다.

이 검사를 Claude Code가 파일을 편집한 뒤 호출하도록 붙일 수 있습니다. 매칭하지 않은 도구로 파일을 쓰거나 사람이 직접 편집하면 해당 훅은 실행되지 않을 수 있습니다. 공개 전 반드시 거쳐야 하는 검사라면 CI에서도 같은 검사를 실행합니다. ‘훅이 성공했다’와 ‘공개된 전체 릴리스 노트에 문제가 없다’는 확인 대상이 다릅니다.

## 짧게 쓰는 스킬은 무엇을 줄였을까

Alex Dunlop이 소개한 Julius Brussee의 실험은 열 가지 개발 과제에서 기본 응답과 짧게 쓰는 스킬의 **출력 토큰 수**를 비교합니다. React가 다시 렌더링되는 이유를 설명할 때는 1,180개가 159개로 줄었지만, 콜백을 async/await로 고칠 때는 387개가 301개로 줄었습니다. 설명이 긴 과제와 코드 자체가 답의 큰 부분인 과제에서 절약할 수 있는 분량이 달랐습니다.

![Caveman 스킬을 사용한 전후의 과제별 출력 토큰 수. React 재렌더링 설명은 87%, 콜백 리팩터링은 22% 줄었고 열 과제의 절감률 평균은 65%였다.](/img/development-notes/caveman-output-benchmark-april.png)

*원문에 실린 벤치마크 표를 제작자의 2026년 4월 11일 판본에서 직접 캡처했습니다. 마지막 열의 65%는 과제별 절감률의 평균입니다. [Julius Brussee의 원본 표](https://github.com/JuliusBrussee/caveman/blob/600e8efcd6aca4006051ca2a889aa8100a9b3967/README.md#benchmarks) · [MIT 라이선스와 저작권 고지](/img/development-notes/caveman-output-benchmark-MIT.txt)*

릴리스 노트에서도 같은 변경 내역을 스킬을 켠 상태와 끈 상태로 한 번씩 주고, 출력 토큰 수 옆에 ‘독자가 다음에 할 일을 알 수 있는가’를 표시합니다. “검색 개선”은 짧지만 독자가 할 일을 놓칩니다. 매 세션에서 읽히는 프로젝트 지침을 줄였을 때는 입력 토큰의 변화를 따로 셉니다.

## 새 세션에서 무엇이 남는지 확인하기

새 대화에서 릴리스 스킬을 호출해 봅니다. 전날의 대화 없이 기준 태그와 후보 변경을 찾을 수 있어야 합니다. 일부러 내부 링크가 있는 줄을 추가하고 검사 결과에 해당 줄이 나오는지도 봅니다. 문체가 맞지 않으면 스킬의 예시를 고칩니다. 링크가 남으면 검사 입력 경로와 훅의 실행 조건을 고칩니다. 한 곳의 긴 프롬프트를 매번 덧붙이지 않아도 수정할 위치가 정해집니다.

## 더 읽기

동작과 설정 위치는 [Claude Code의 스킬 문서](https://code.claude.com/docs/ko/skills)과 [Claude Code의 훅 문서](https://code.claude.com/docs/ko/hooks-guide)에서 확인할 수 있습니다. 세션 간 기억과 출력 비용을 다룬 사례는 [세션을 넘기는 메모리 사례](https://www.reddit.com/r/ClaudeAI/comments/1mdfxtb/how_i_solved_the_biggest_problem_with_claude_lack/), [출력 토큰을 줄인 실험 · 저자 공유 전문](https://medium.com/vibe-coding/i-cut-claude-codes-output-tokens-by-75-why-did-nobody-tell-me-3275138852e2)입니다.

모델을 바꾸거나 에이전트를 직접 실행한 기록에는 [Gemma를 코딩 도우미에 연결한 실험 · 공개 부분](https://medium.com/@joe.njenga/i-tried-gemma-4-on-claude-code-and-found-new-free-google-coding-beast-6d0995ba8645), [Gemma 모델 구성 소개 · 공개 부분](https://medium.com/ai-software-engineer/gemma-4-google-just-released-an-open-source-ai-model-for-developers-9358c440b084), [VPS의 개인 작업 에이전트 · 공개 부분](https://medium.com/write-a-catalyst/what-apple-and-google-couldnt-build-one-developer-made-with-clawdbot-b94125633790)이 있습니다. 추가 자료는 [Claude Code 글 모음](https://medium.com/@joe.njenga/list/claude-code-bd02c285e37f)와 [Claude Code 뉴스레터](https://newsletter.claudecodemasterclass.com/)에 모여 있습니다. [개발자의 구독 도구 사용기](https://jacob.blog/the-5-paid-subscriptions-i-actually-use-in-2026-as-a-staff-software-engineer-b4261c2e1012)은 원문 본문을 확인할 수 없어 서지 안내로만 남깁니다.
