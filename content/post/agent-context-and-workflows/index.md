---
slug: agent-context-and-workflows
title: "코딩 에이전트가 다음 실행에서도 일을 이어가려면"
date: 2026-12-04
description: "반복해서 읽힐 지침, 갱신할 지식, 실행 중인 작업의 상태를 서로 다른 수명으로 관리하는 방법을 살펴봅니다."
categories: ["Software"]
tags: ["개발 노트"]
---

문서 세 개를 검색 색인에 넣는 작업을 에이전트에게 맡겼습니다. 두 번째 문서를 저장한 직후 프로그램이 꺼졌고, 작업 메모에는 ‘첫 번째 문서 완료’만 남았습니다. 여기서 “아까 하던 데부터 계속해”라고 하면 두 번째 문서를 다시 넣을 수도, 이미 끝났다고 짐작해 건너뛸 수도 있습니다. 어느 쪽이 맞는지는 대화보다 저장된 결과가 잘 말해 줍니다.

## 무엇을 이어서 처리할지 식별하기

입력으로 `intro.md`, `setup.md`, `faq.md`를 받는 작은 색인기를 생각해 봅시다. 요구사항은 경로별로 최신 검색 문서가 하나씩 남는 것입니다. 이때 ‘문서 2번’은 좋은 식별자가 아닙니다. 파일 하나를 앞에 추가하면 순서가 바뀝니다. 경로는 문서를 구분하고, 파일 내용의 해시와 파서 버전은 그 결과를 재사용해도 되는지 알려 줍니다.

| 경로 | 현재 입력 | 저장된 색인 | 재개 시 결정 |
|---|---|---|---|
| intro.md | 해시 A, 파서 2 | 해시 A, 파서 2 | 기존 색인 사용 |
| setup.md | 해시 B, 파서 2 | 해시 B, 파서 1 | 새 파서로 다시 생성 |
| faq.md | 해시 C, 파서 2 | 행 없음 | 새로 생성 |

해시는 같아도 파서가 바뀌면 제목이나 절을 추출하는 방식이 달라질 수 있습니다. 작업 시작 시 이번 입력 목록과 파서 버전을 고정하고, 읽어 들인 바이트의 해시를 그 목록과 대조합니다. 실행 중 원문이 바뀌면 그 항목을 새 입력으로 다시 잡아야 합니다. 예전 해시를 붙인 채 새 텍스트를 저장하면 다음 실행도 틀린 결과를 믿게 됩니다.

Yanli Liu의 코드 그래프 비교에서 드러난 실패는 파일 이름을 바꿨는데 옛 이름의 노드는 남고 새 이름은 빠지는 경우입니다. 문서 색인에서도 같은 시험을 할 수 있습니다. `setup.md`를 `install.md`로 바꿔 한 번 더 실행한 뒤, 새 경로를 검색할 수 있는지와 옛 경로가 결과에서 사라졌는지를 모두 봅니다. 현재 목록의 해시만 검사하면 옛 행이 남은 사실을 놓칩니다. 전체 목록을 성공적으로 읽은 실행에서만 사라진 경로를 지우면, 입력을 절반만 읽고 멈춘 경우와도 구분할 수 있습니다.

![code-review-graph의 증분 업데이트 도식. 저장 또는 커밋 후 변경 파일 두 개와 의존 파일 세 개를 찾고 해시를 확인해 다시 파싱한다.](/img/development-notes/code-review-graph-incremental-update.png)

*Liu가 비교한 도구 중 하나인 code-review-graph의 공식 도식입니다. 가운데 두 줄을 보면 파일 자체가 바뀐 경우와 그 파일을 참조해 영향을 받는 경우를 따로 찾습니다. 아래의 약 2.5초는 이 도식에 적힌 예시 시간입니다. 파일 이름을 바꿨을 때 옛 노드가 사라졌는지는 결과 그래프에서 별도로 확인해야 합니다. [프로젝트 원본 도식](https://github.com/tirth8205/code-review-graph/blob/459e762457cb70151a0dcc8be95072866dd5206f/diagrams/diagram4_incremental_update.png) · [MIT 라이선스](/img/development-notes/code-review-graph-MIT.txt)*

## 재개 지점은 출력이 확정된 곳에 둡니다

작은 구현에서는 색인 행에 경로, 입력 해시, 파서 버전, 검색용 본문을 함께 둡니다. 경로를 기본 키로 두고 이 네 값을 한 트랜잭션에서 교체하면 성공 여부를 확인할 곳이 한 군데입니다. 저장 중 종료되면 이전 행이 남거나 새 행이 커밋됩니다. 다시 실행할 때 같은 해시와 버전이 이미 있으면 넘어가고, 다르면 다시 색인합니다.

이 원리는 ‘색인 저장’과 ‘완료 표시’가 다른 시스템에 있을 때 더 중요합니다. 외부 검색엔진에 문서를 추가한 다음 작업 파일에 체크하는 두 동작은 함께 커밋되지 않습니다. 둘 사이에 멈췄다가 같은 입력을 재전송해도 **같은 문서 키를 덮어쓰도록** 만들 수 있는지 확인합니다. 외부 알림처럼 반복할 때마다 다른 효과가 나는 작업에는 이 방법만으로 충분하지 않습니다. LangGraph의 체크포인트 문서도 작업 상태의 저장 시점과 재실행 범위를 구분합니다. [LangGraph 상태 저장](https://docs.langchain.com/oss/python/langgraph/persistence)

Gao Dalie의 상태 그래프 예시는 검사 통과와 재시도 횟수 초과를 모두 종료 조건에 둡니다. 색인기에서는 두 종료 이유를 따로 남겨야 합니다. 입력이 손상돼 같은 파서가 세 번 실패한 문서까지 ‘완료’로 집계하면 다음 실행은 복구할 대상을 잃습니다. 그 경로에는 마지막 오류와 입력 해시를 남기고, 원문이나 파서가 바뀌면 다시 시도할 수 있습니다.

## 지침과 작업 기록에 서로 다른 일을 맡깁니다

저장소 지침에는 테스트 명령과 함께 ‘저장된 경로 집합이 입력 목록과 같고 각 문서의 해시와 파서 버전까지 일치하면 완료’라고 적을 수 있습니다. 이번 실행의 대상 목록과 실패한 문서는 실행 기록에 둡니다. 이전에 찾은 함수의 호출처처럼 코드에서 얻은 정보에는 확인한 리비전을 붙이고, 코드가 바뀌면 다시 찾습니다. 그러면 새 세션에 긴 대화 전체를 넘길 필요가 줄어듭니다.

여러 도구가 같은 색인기를 고친다면 검사 명령을 한 문서에서 관리할 수 있습니다. Anubhav는 도구 전용 지침에서 공통 지침을 불러오는 예를 듭니다. 이렇게 하면 테스트 명령을 두 군데에서 따로 고칠 필요가 줄어듭니다. 새 세션을 열어 실제로 읽힌 파일을 확인해야 어느 한 도구만 오래된 지침을 따르는 상황을 발견할 수 있습니다.

Aayush Ostwal은 작업을 바꿀 때 세션의 목표, 완료한 일, 미결 사항과 다음 행동을 파일에 남깁니다. 색인기라면 “다음에는 세 번째 파일부터”보다 “이번 입력 목록과 저장된 경로·해시를 대조하고 누락분을 처리한다”가 나은 인수 메모입니다. 다른 워커가 그 사이 작업을 끝내도 이 지시로 다시 시작할 수 있습니다.

## 멈춘 위치를 바꿔 결과를 비교합니다

재개 기능은 중간에 한 번 멈춰 보면 확인할 수 있습니다. 두 번째 행의 커밋 전과 직후에 각각 중단한 뒤, 두 실행 모두가 같은 세 경로와 같은 내용으로 끝나는지 비교합니다. 한 파일의 본문만 바꿨을 때는 그 파일만 다시 처리되어야 합니다. 이렇게 완료 기준을 쓰면 에이전트가 “끝났다”라고 적은 문장 대신 색인 결과 자체로 진행 상황을 판단할 수 있습니다.

Youssef Hosni는 주기적으로 실행하기 전에 수동 실행과 읽기 전용 검증을 나눕니다. 색인기라면 입력을 전혀 바꾸지 않고 한 번 더 돌려 봅니다. 그 뒤 별도의 조회로 세 행의 키·내용을 대조하고, 변경 처리 건수가 0인지 확인합니다. 이렇게 해야 매일 실행됐다는 보고와 매일 다시 쓴 색인을 구별할 수 있습니다.

Sumit Pandey가 배포한 지침 템플릿은 프로젝트의 검사 명령을 빈칸으로 둡니다. 색인기라면 이 칸을 채울 때 먼저 일부러 오래된 파서 버전을 넣어 검사에 걸리는지 봅니다. 오래된 행을 적발하고 재색인 뒤 통과하면 에이전트도 재시도의 결과를 확인할 수 있습니다. 반면 제목 없는 문서를 어느 범주에 넣을지 정하지 않았다면, 같은 검사를 거듭 실행해도 분류 기준은 생기지 않습니다. 그 항목은 결정할 질문과 함께 남겨 둡니다.

## 함께 읽은 글

- **지침과 작업 기억**  [모델을 바꿀 때 프롬프트 점검하기](https://blog.vijayasekhardeepak.com/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5-e57c6275efe0) · [저자가 공개한 글](https://read.vijayasekhardeepak.com/p/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5) · [코딩을 위임하고 결과 확인하기 · 공개 미리보기](https://medium.com/codetodeploy/how-to-use-claude-like-a-senior-engineer-not-a-chatbot-6490dcaf1614) · [규칙 파일을 만든 개발자의 경험 · 저자 공유 전문](https://www.towardsdeeplearning.com/i-built-a-monster-claude-md-and-my-coding-agent-got-scary-good-31f7fc24df7f) · [다음 세션까지 필요한 맥락 · 공개 미리보기](https://medium.com/artificial-corner/before-you-use-claude-create-this-file-22049120b48a) · [실제 저장소의 지침 파일 읽기](https://medium.com/@n913239/apple-ships-a-claude-md-91-lines-not-one-wasted-what-about-yours-e925cfb65448) · [저장소 지침을 간결하게 쓰는 법 · 저자 공유 전문](https://ai.plainenglish.io/how-i-actually-use-claude-code-as-a-senior-engineer-ab58c81c5a0d) · [여러 에이전트가 공유하는 지침 · 저자 공유 전문](https://medium.com/data-science-collective/anthropic-said-no-to-the-most-requested-feature-in-claude-code-8109051f804b)
- **검색 자료 갱신**  [문서 검색과 지식 그래프](https://secret-dev.medium.com/beyond-rag-how-googles-open-knowledge-format-okf-is-replacing-the-vector-database-2ffb5bc2f8eb) · [코드의 호출 관계를 여러 번 묻는 비용 · 저자 공유 전문](https://medium.com/ai-all-in/andrej-karpathys-fix-for-llm-memory-works-on-code-too-9a9e38b18b4e) · [부족한 기능만 확장하기 · 공개 미리보기](https://divadsanders.medium.com/4-skills-that-fix-95-of-claude-codes-problems-hero-claude-stack-440b6a55bd74) · [데이터 엔지니어링에서 에이전트 쓰기 · 공개 미리보기](https://code.likeagirl.io/the-secret-to-using-claude-code-to-manage-data-engineering-02961de14ea7)
- **실행과 재개**  [하네스라는 용어의 뜻 · 공개 미리보기](https://generativeai.pub/8-new-ai-terms-you-should-know-to-be-ahead-of-90-of-people-b898cc0ebd1a) · [트리거와 종료 조건을 갖춘 루프 · 저자 공유 전문](https://levelup.gitconnected.com/how-to-create-loops-with-claude-code-a-practical-guide-to-agentic-automation-6f422390a143) · [n8n 자동화의 실패 처리 · 공개 미리보기](https://medium.com/@JustSnehal/10-n8n-workflows-you-should-steal-immediately-because-they-run-80-of-a-modern-business-465d7e51d7de) · [의존성이 있는 작업을 그래프로 표현하기 · 저자 공유 전문](https://medium.com/@GaoDalie_AI/forget-loop-engineering-graph-engineering-is-about-this-713a9cf2e985) · [에이전트 프레임워크를 고르는 질문](https://medium.com/@writertripathi/langchain-and-langgraph-are-dead-so-what-to-use-4a6033621fce)
