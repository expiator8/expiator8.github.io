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

## 재개 지점은 출력이 확정된 곳에 둡니다

작은 구현에서는 색인 행에 경로, 입력 해시, 파서 버전, 검색용 본문을 함께 둡니다. 경로를 기본 키로 두고 이 네 값을 한 트랜잭션에서 교체하면 성공 여부를 확인할 곳이 한 군데입니다. 저장 중 종료되면 이전 행이 남거나 새 행이 커밋됩니다. 다시 실행할 때 같은 해시와 버전이 이미 있으면 넘어가고, 다르면 다시 색인합니다.

이 원리는 ‘색인 저장’과 ‘완료 표시’가 다른 시스템에 있을 때 더 중요합니다. 외부 검색엔진에 문서를 추가한 다음 작업 파일에 체크하는 두 동작은 함께 커밋되지 않습니다. 둘 사이에 멈췄다가 같은 입력을 재전송해도 **같은 문서 키를 덮어쓰도록** 만들 수 있는지 확인합니다. 외부 알림처럼 반복할 때마다 다른 효과가 나는 작업에는 이 방법만으로 충분하지 않습니다. LangGraph의 체크포인트 문서도 작업 상태의 저장 시점과 재실행 범위를 구분합니다. [LangGraph 상태 저장](https://docs.langchain.com/oss/python/langgraph/persistence)

## 지침과 작업 기록에 서로 다른 일을 맡깁니다

저장소 지침에는 테스트 명령과 함께 ‘고정한 입력 목록의 모든 문서에서 해시·파서 버전이 일치하면 완료’라고 적을 수 있습니다. 이번 실행의 대상 목록과 실패한 문서는 실행 기록에 둡니다. 이전에 찾은 함수의 호출처처럼 코드에서 얻은 정보에는 확인한 리비전을 붙이고, 코드가 바뀌면 다시 찾습니다. 그러면 새 세션에 긴 대화 전체를 넘길 필요가 줄어듭니다.

재개 기능은 중간에 한 번 멈춰 보면 확인할 수 있습니다. 두 번째 행의 커밋 전과 직후에 각각 중단한 뒤, 두 실행 모두가 같은 세 경로와 같은 내용으로 끝나는지 비교합니다. 한 파일의 본문만 바꿨을 때는 그 파일만 다시 처리되어야 합니다. 이렇게 완료 기준을 쓰면 에이전트가 “끝났다”라고 적은 문장 대신 색인 결과 자체로 진행 상황을 판단할 수 있습니다.

## 함께 읽은 글

- **지침과 작업 기억**  [모델을 바꿀 때 프롬프트 점검하기](https://blog.vijayasekhardeepak.com/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5-e57c6275efe0) · [저자가 공개한 글](https://read.vijayasekhardeepak.com/p/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5) · [코딩을 위임하고 결과 확인하기 · 공개 미리보기](https://medium.com/codetodeploy/how-to-use-claude-like-a-senior-engineer-not-a-chatbot-6490dcaf1614) · [규칙 파일을 만든 개발자의 경험 · 공개 미리보기](https://www.towardsdeeplearning.com/i-built-a-monster-claude-md-and-my-coding-agent-got-scary-good-31f7fc24df7f) · [다음 세션까지 필요한 맥락 · 공개 미리보기](https://medium.com/artificial-corner/before-you-use-claude-create-this-file-22049120b48a) · [실제 저장소의 지침 파일 읽기](https://medium.com/@n913239/apple-ships-a-claude-md-91-lines-not-one-wasted-what-about-yours-e925cfb65448) · [저장소 지침을 간결하게 쓰는 법 · 공개 미리보기](https://ai.plainenglish.io/how-i-actually-use-claude-code-as-a-senior-engineer-ab58c81c5a0d) · [여러 에이전트가 공유하는 지침 · 공개 미리보기](https://medium.com/data-science-collective/anthropic-said-no-to-the-most-requested-feature-in-claude-code-8109051f804b)
- **검색 자료 갱신**  [문서 검색과 지식 그래프](https://secret-dev.medium.com/beyond-rag-how-googles-open-knowledge-format-okf-is-replacing-the-vector-database-2ffb5bc2f8eb) · [코드의 호출 관계를 여러 번 묻는 비용 · 공개 미리보기](https://medium.com/ai-all-in/andrej-karpathys-fix-for-llm-memory-works-on-code-too-9a9e38b18b4e) · [부족한 기능만 확장하기 · 공개 미리보기](https://divadsanders.medium.com/4-skills-that-fix-95-of-claude-codes-problems-hero-claude-stack-440b6a55bd74) · [데이터 엔지니어링에서 에이전트 쓰기 · 공개 미리보기](https://code.likeagirl.io/the-secret-to-using-claude-code-to-manage-data-engineering-02961de14ea7)
- **실행과 재개**  [하네스라는 용어의 뜻 · 공개 미리보기](https://generativeai.pub/8-new-ai-terms-you-should-know-to-be-ahead-of-90-of-people-b898cc0ebd1a) · [트리거와 종료 조건을 갖춘 루프 · 공개 미리보기](https://levelup.gitconnected.com/how-to-create-loops-with-claude-code-a-practical-guide-to-agentic-automation-6f422390a143) · [n8n 자동화의 실패 처리 · 공개 미리보기](https://medium.com/@JustSnehal/10-n8n-workflows-you-should-steal-immediately-because-they-run-80-of-a-modern-business-465d7e51d7de) · [의존성이 있는 작업을 그래프로 표현하기 · 공개 미리보기](https://medium.com/@GaoDalie_AI/forget-loop-engineering-graph-engineering-is-about-this-713a9cf2e985) · [에이전트 프레임워크를 고르는 질문](https://medium.com/@writertripathi/langchain-and-langgraph-are-dead-so-what-to-use-4a6033621fce)
