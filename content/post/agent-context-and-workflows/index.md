---
slug: agent-context-and-workflows
title: "코딩 에이전트가 다음 실행에서도 일을 이어가려면"
date: 2026-12-04
description: "중간에 멈춘 색인 작업을 다시 시작할 때, 대화나 작업 메모 대신 저장된 결과로 이어갈 지점을 판단하는 방법을 살펴봅니다."
categories: ["Software"]
tags: ["개발 노트"]
---

문서 세 개를 검색 색인에 넣는 작업을 에이전트에게 맡겼습니다. 두 번째 문서를 저장한 직후 프로그램이 꺼졌고, 작업 메모에는 ‘첫 번째 문서 완료’만 남았습니다. 여기서 “아까 하던 데부터 계속해”라고 하면, 에이전트는 두 번째 문서를 다시 넣을 수도 있고 이미 끝났다고 짐작해 건너뛸 수도 있습니다. 어느 쪽이 맞는지는 대화보다 실제로 저장된 결과를 보고 판단해야 합니다.

## 무엇을 이어서 처리할지 식별하기

이어서 처리할 문서는 순서 번호가 아니라 경로와 내용으로 식별합니다. 입력으로 `intro.md`, `setup.md`, `faq.md`를 받는 작은 색인기를 생각해 봅시다. 요구사항은 경로마다 최신 내용으로 만든 검색 문서가 하나씩 남는 것입니다. 이때 ‘문서 2번’은 좋은 식별자가 아닙니다. 목록 앞에 파일 하나만 추가해도 번호가 밀리기 때문입니다. 문서는 경로로 구분하고, 파일 내용의 해시와 파서(문서에서 제목과 절을 뽑는 코드) 버전으로 기존 색인을 재사용해도 되는지 판단합니다.

| 경로 | 현재 입력 | 저장된 색인 | 재개 시 결정 |
|---|---|---|---|
| intro.md | 해시 A, 파서 2 | 해시 A, 파서 2 | 기존 색인 사용 |
| setup.md | 해시 B, 파서 2 | 해시 B, 파서 1 | 새 파서로 다시 생성 |
| faq.md | 해시 C, 파서 2 | 행 없음 | 새로 생성 |

`setup.md`처럼 해시가 같아도 파서가 바뀌었다면 다시 만들어야 합니다. 새 파서는 제목이나 절을 다르게 추출할 수 있기 때문입니다. 작업을 시작할 때 이번에 처리할 입력 목록과 파서 버전을 고정합니다. 파일을 읽을 때는 읽어 들인 바이트의 해시를 그 목록과 대조합니다. 실행 도중 원문이 바뀌었다면 그 파일은 새 입력으로 다시 등록해야 합니다. 해시는 실제로 색인한 바로 그 바이트에서 계산해 본문과 함께 저장합니다. 본문과 다른 시점에 계산한 해시를 함께 저장하면 기록이 어긋납니다. 예를 들어 새 원문의 해시에 옛 본문을 저장하면, 다음 실행은 같은 해시를 보고 옛 본문을 최신으로 믿어 그 파일을 건너뜁니다.

파일 이름이 바뀌는 경우도 따로 시험해야 합니다. Yanli Liu가 [코드 그래프 도구를 비교한 글](https://medium.com/ai-all-in/andrej-karpathys-fix-for-llm-memory-works-on-code-too-9a9e38b18b4e)에서 드러난 실패가 이 경우입니다. 코드 그래프(파일·함수 사이의 관계를 노드와 간선으로 저장한 것)에서 파일 이름을 바꾸자 옛 이름의 노드는 남고 새 이름의 노드는 빠졌습니다. 문서 색인에서도 같은 시험을 할 수 있습니다. `setup.md`를 `install.md`로 바꿔 한 번 더 실행한 뒤 두 가지를 봅니다. 새 경로로 검색되는지, 그리고 옛 경로가 결과에서 사라졌는지입니다. 현재 목록의 해시만 검사하면 옛 행이 남은 사실을 놓칩니다. 사라진 경로는 입력 목록 전체를 끝까지 읽은 실행에서만 지웁니다. 그래야 입력을 절반만 읽고 멈춘 경우와 구분됩니다.

![code-review-graph의 증분 업데이트 도식. 저장 또는 커밋 후 변경 파일 두 개와 의존 파일 세 개를 찾고 해시를 확인해 다시 파싱한다.](/img/development-notes/code-review-graph-incremental-update.png)

*Liu가 비교한 도구 중 하나인 code-review-graph의 공식 도식입니다. 가운데 두 줄을 보면 파일 자체가 바뀐 경우와, 그 파일을 참조해서 영향을 받는 경우를 따로 찾습니다. 아래의 약 2.5초는 이 도식에 적힌 예시 시간입니다. 파일 이름을 바꿨을 때 옛 노드가 사라졌는지는 결과 그래프에서 따로 확인해야 합니다. [프로젝트 원본 도식](https://github.com/tirth8205/code-review-graph/blob/459e762457cb70151a0dcc8be95072866dd5206f/diagrams/diagram4_incremental_update.png) · [MIT 라이선스](/img/development-notes/code-review-graph-MIT.txt)*

## 완료 여부는 저장된 색인 행으로 판단합니다

다시 시작할 위치는 작업 메모가 아니라 실제로 커밋된 색인 행을 보고 정합니다. 작은 구현이라면 색인 행 하나에 경로, 입력 해시, 파서 버전, 검색용 본문을 함께 저장합니다. 경로를 기본 키로 두고 이 네 값을 한 트랜잭션에서 교체하면, 성공했는지 확인할 곳이 이 행 하나로 줄어듭니다. 저장 도중 꺼져도 이전 행이 남거나 새 행이 커밋되거나 둘 중 하나입니다. 다시 실행할 때 같은 해시와 파서 버전이 이미 있으면 건너뛰고, 다르면 다시 색인합니다.

색인 저장과 완료 표시가 서로 다른 시스템에 있으면 이 원리가 더 중요해집니다. 예를 들어 외부 검색엔진에 문서를 추가한 다음 작업 파일에 완료를 체크한다면, 두 동작은 함께 커밋되지 않습니다. 그 사이에 멈추면 문서는 들어갔는데 체크는 없는 상태가 남습니다. 그래서 같은 입력을 다시 보내도 문서가 하나 더 생기지 않고 **같은 문서 키를 덮어쓰도록** 만들 수 있는지 확인합니다. 다만 외부 알림처럼 반복할 때마다 효과가 새로 생기는 작업에는 이것만으로 부족합니다. LangGraph의 체크포인트(실행 중간에 저장한 상태) 문서도 상태를 언제 저장하는지와 다시 실행할 때 어디부터 도는지를 구분합니다. [LangGraph 상태 저장](https://docs.langchain.com/oss/python/langgraph/persistence)

실행을 끝낸 이유도 구분해 남깁니다. Gao Dalie가 [의존성이 있는 작업을 그래프로 표현하는 글](https://medium.com/@GaoDalie_AI/forget-loop-engineering-graph-engineering-is-about-this-713a9cf2e985)에서 든 상태 그래프 예시는 검사 통과와 재시도 횟수 초과를 모두 종료 조건으로 둡니다. 둘 다 실행을 끝내지만 뜻은 다릅니다. 색인기에서 입력이 손상돼 같은 파서가 세 번 실패한 문서까지 ‘완료’로 집계하면, 다음 실행은 무엇을 복구해야 하는지 알 수 없습니다. 그런 경로에는 마지막 오류와 입력 해시를 남깁니다. 그러면 원문이나 파서가 바뀌었을 때 그 문서를 다시 시도할 수 있습니다.

## 지침과 작업 기록에 서로 다른 일을 맡깁니다

실행이 바뀌어도 유지되는 규칙은 저장소 지침에, 이번 실행에만 해당하는 상태는 실행 기록에 둡니다. 무엇을 지침·스킬·기록 가운데 어디에 둘지는 [코딩 도우미에 반복 작업을 맡기는 세 가지 위치](/p/claude-code-skills-and-hooks/)에서 정리했습니다. 색인기라면 지침에는 테스트 명령과 함께 ‘저장된 경로 집합이 입력 목록과 같고, 문서마다 해시와 파서 버전까지 일치하면 완료’ 같은 기준을 적습니다. 이번 실행의 대상 목록과 실패한 문서는 실행 기록에 둡니다. 이전에 찾은 함수의 호출처처럼 코드에서 얻은 정보에는 확인한 리비전을 붙여 두고, 코드가 바뀌면 다시 찾습니다.

여러 도구가 같은 색인기를 고친다면 검사 명령은 한 문서에서 관리합니다. 한 글은 [도구 전용 지침 파일이 공통 지침 파일을 불러오게 하는 예](https://medium.com/data-science-collective/anthropic-said-no-to-the-most-requested-feature-in-claude-code-8109051f804b)를 듭니다. 그러면 테스트 명령을 두 군데서 따로 고치지 않아도 됩니다. 새 세션을 열어 실제로 읽힌 파일을 확인하면, 한 도구만 오래된 지침을 따르는 상황도 찾을 수 있습니다.

Aayush Ostwal은 [다음 세션에 넘길 맥락을 다룬 글](https://medium.com/artificial-corner/before-you-use-claude-create-this-file-22049120b48a)에서, 작업을 바꿀 때 세션의 목표, 완료한 일, 미결 사항, 다음 행동을 파일에 남깁니다. 색인기의 인수 메모라면 “다음에는 세 번째 파일부터”보다 “이번 입력 목록과 저장된 경로·해시를 대조해 빠진 문서를 처리한다”가 낫습니다. 그사이 다른 워커가 작업을 끝냈더라도 이 지시대로 다시 시작할 수 있습니다.

## 멈춘 위치를 바꿔 결과를 비교합니다

재개 기능은 일부러 다른 지점에서 멈춰 보고, 결과가 같게 끝나는지로 확인합니다. 두 번째 행을 커밋하기 직전과 직후에 각각 중단했다가 다시 실행해, 두 경우 모두 같은 세 경로와 같은 내용으로 끝나는지 비교합니다. 한 파일의 본문만 바꿨을 때는 그 파일만 다시 처리되어야 합니다. 완료 기준을 이렇게 결과로 적어 두면, 에이전트가 “끝났다”라고 쓴 문장이 아니라 색인 결과 자체로 진행 상황을 판단할 수 있습니다.

주기적으로 실행하게 만들기 전에는 수동 실행과 읽기 전용 검증을 나눠 해 봅니다. 색인기라면 입력을 전혀 바꾸지 않고 한 번 더 돌립니다. 그 뒤 별도의 조회로 세 행의 키와 내용을 대조하고, 변경 처리 건수가 0인지 확인합니다. 이렇게 해야 ‘매일 실행됐다’는 보고와 ‘매일 색인을 다시 썼다’는 사실을 구별할 수 있습니다.

공개된 지침 템플릿에는 프로젝트의 검사 명령을 빈칸으로 둔 것이 있습니다. 색인기라면 이 칸을 채운 뒤, 먼저 오래된 파서 버전으로 만든 행을 일부러 넣어 검사에 걸리는지 봅니다. 검사가 오래된 행을 적발하고 재색인 뒤에는 통과한다면, 에이전트도 그 검사로 재시도 결과를 확인할 수 있습니다. 반면 제목 없는 문서를 어느 범주에 넣을지 아직 정하지 않았다면, 같은 검사를 몇 번 실행해도 분류 기준은 생기지 않습니다. 그런 항목은 사람이 결정할 질문과 함께 남겨 둡니다.

정리하면, 다음 실행이 일을 이어받을 근거는 대화나 ‘완료’라는 메모가 아니라 저장된 결과입니다. 오래 쓸 규칙은 지침에, 이번 실행의 상태는 실행 기록에 두고, 완료 여부는 경로·해시·파서 버전을 입력 목록과 대조해 판단합니다.

## 함께 읽은 글

- **지침과 작업 기억**  [모델을 바꿀 때 프롬프트 점검하기](https://blog.vijayasekhardeepak.com/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5-e57c6275efe0) · [저자가 공개한 글](https://read.vijayasekhardeepak.com/p/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5) · [코딩을 위임하고 결과 확인하기 · 공개 미리보기](https://medium.com/codetodeploy/how-to-use-claude-like-a-senior-engineer-not-a-chatbot-6490dcaf1614) · [규칙 파일을 만든 개발자의 경험 · 저자 공유 전문](https://www.towardsdeeplearning.com/i-built-a-monster-claude-md-and-my-coding-agent-got-scary-good-31f7fc24df7f) · [다음 세션까지 필요한 맥락 · 공개 미리보기](https://medium.com/artificial-corner/before-you-use-claude-create-this-file-22049120b48a) · [실제 저장소의 지침 파일 읽기](https://medium.com/@n913239/apple-ships-a-claude-md-91-lines-not-one-wasted-what-about-yours-e925cfb65448) · [저장소 지침을 간결하게 쓰는 법 · 저자 공유 전문](https://ai.plainenglish.io/how-i-actually-use-claude-code-as-a-senior-engineer-ab58c81c5a0d) · [여러 에이전트가 공유하는 지침 · 저자 공유 전문](https://medium.com/data-science-collective/anthropic-said-no-to-the-most-requested-feature-in-claude-code-8109051f804b)
- **검색 자료 갱신**  [문서 검색과 지식 그래프](https://secret-dev.medium.com/beyond-rag-how-googles-open-knowledge-format-okf-is-replacing-the-vector-database-2ffb5bc2f8eb) · [코드의 호출 관계를 여러 번 묻는 비용 · 저자 공유 전문](https://medium.com/ai-all-in/andrej-karpathys-fix-for-llm-memory-works-on-code-too-9a9e38b18b4e) · [부족한 기능만 확장하기 · 공개 미리보기](https://divadsanders.medium.com/4-skills-that-fix-95-of-claude-codes-problems-hero-claude-stack-440b6a55bd74) · [데이터 엔지니어링에서 에이전트 쓰기 · 공개 미리보기](https://code.likeagirl.io/the-secret-to-using-claude-code-to-manage-data-engineering-02961de14ea7)
- **실행과 재개**  [하네스라는 용어의 뜻 · 공개 미리보기](https://generativeai.pub/8-new-ai-terms-you-should-know-to-be-ahead-of-90-of-people-b898cc0ebd1a) · [트리거와 종료 조건을 갖춘 루프 · 저자 공유 전문](https://levelup.gitconnected.com/how-to-create-loops-with-claude-code-a-practical-guide-to-agentic-automation-6f422390a143) · [n8n 자동화의 실패 처리 · 공개 미리보기](https://medium.com/@JustSnehal/10-n8n-workflows-you-should-steal-immediately-because-they-run-80-of-a-modern-business-465d7e51d7de) · [의존성이 있는 작업을 그래프로 표현하기 · 저자 공유 전문](https://medium.com/@GaoDalie_AI/forget-loop-engineering-graph-engineering-is-about-this-713a9cf2e985) · [에이전트 프레임워크를 고르는 질문](https://medium.com/@writertripathi/langchain-and-langgraph-are-dead-so-what-to-use-4a6033621fce)
