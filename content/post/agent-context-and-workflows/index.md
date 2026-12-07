---
slug: agent-context-and-workflows
title: "코딩 에이전트가 다음 실행에서도 일을 이어가려면"
date: 2026-12-04
description: "반복해서 읽힐 지침, 갱신할 지식, 실행 중인 작업의 상태를 서로 다른 수명으로 관리하는 방법을 살펴봅니다."
categories: ["Software"]
tags: ["개발 노트"]
---

어제 찾았던 함수의 호출처를 오늘 다시 묻자 에이전트가 똑같은 탐색을 반복합니다. 반대로 지난 대화를 전부 돌려주면 이미 바뀐 코드까지 현재 사실처럼 받아들일 수 있습니다. 반복될 지침, 코드에서 다시 확인해야 할 사실, 이번 작업의 중간 결과를 나누면 어느 부분을 재사용할지 정하기 쉬워집니다.

## 반복되는 설명은 어디까지 저장할까

테스트 명령처럼 오래 쓰는 지침은 저장소에서 관리할 수 있습니다. 반면 ‘지금 3개 파일 중 2개를 고쳤다’는 정보는 다음 작업까지 따라가면 혼동을 줍니다. 지침을 추가할 때는 어떤 실수를 막는지, 바뀌었을 때 누가 갱신할지를 함께 정합니다.

- 저자가 공개한 전문은 마이그레이션을 예로 들어 바꿀 대상, 통과할 검사, 갱신할 문서를 완료 조건으로 적습니다. 막연하게 더 고민해 달라는 주문과 결과를 검증할 수 있는 지시의 차이를 보여줍니다. [모델을 바꿀 때 프롬프트 점검하기](https://blog.vijayasekhardeepak.com/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5-e57c6275efe0) [저자가 공개한 글](https://read.vijayasekhardeepak.com/p/anthropic-just-revealed-12-new-rules-for-prompting-claude-opus-5-5)
- 도구를 검색창처럼 사용할 때와 저장소에 변경을 가하게 할 때의 책임 차이를 짚습니다. [코딩을 위임하고 결과 확인하기 · 공개 미리보기](https://medium.com/codetodeploy/how-to-use-claude-like-a-senior-engineer-not-a-chatbot-6490dcaf1614)
- 저자는 양자화 구현에서 반복해서 만난 문제를 지침에 반영했습니다. 컴파일에 성공한 코드에서도 잘못된 가정이 어디서 들어오는지가 관찰 대상입니다. [규칙 파일을 만든 개발자의 경험 · 공개 미리보기](https://www.towardsdeeplearning.com/i-built-a-monster-claude-md-and-my-coding-agent-got-scary-good-31f7fc24df7f)
- 번번이 배경을 다시 설명하던 경험에서 재사용할 정보를 Markdown에 보관하는 방식을 제안합니다. [다음 세션까지 필요한 맥락 · 공개 미리보기](https://medium.com/artificial-corner/before-you-use-claude-create-this-file-22049120b48a)
- 공개된 지침을 사례로 삼아 일반적인 작성 요령과 실제 저장소가 필요로 한 예외가 갈리는 지점을 찾아봅니다. [실제 저장소의 지침 파일 읽기](https://medium.com/@n913239/apple-ships-a-claude-md-91-lines-not-one-wasted-what-about-yours-e925cfb65448)
- 저자는 루트 지침에는 도구가 모르는 프로젝트 맥락을 남기고, 작업별 지침을 다르게 제공하는 방식을 설명합니다. [저장소 지침을 간결하게 쓰는 법 · 공개 미리보기](https://ai.plainenglish.io/how-i-actually-use-claude-code-as-a-senior-engineer-ab58c81c5a0d)
- 서로 다른 도구가 지침 파일을 읽는 방식 때문에 같은 규칙이 복제되는 문제를 다룹니다. 지원 여부는 사용할 도구의 버전에서 확인할 항목입니다. [여러 에이전트가 공유하는 지침 · 공개 미리보기](https://medium.com/data-science-collective/anthropic-said-no-to-the-most-requested-feature-in-claude-code-8109051f804b)

## 검색 결과를 저장할 때 갱신 조건도 정합니다

코드 검색을 빠르게 하려고 호출 그래프를 보관한다면 참조한 커밋을 함께 적어 둡니다. 함수 이동 뒤에도 오래된 그래프를 그대로 답으로 쓰면 탐색 시간은 줄고 정답률도 함께 떨어집니다.

- 임베딩으로 비슷한 문단을 찾는 방법과 이미 연결된 문서를 따라가는 방법을 비교합니다. [문서 검색과 지식 그래프](https://secret-dev.medium.com/beyond-rag-how-googles-open-knowledge-format-okf-is-replacing-the-vector-database-2ffb5bc2f8eb)
- 같은 호출처 질문을 할 때마다 저장소를 처음부터 읽는 사례로, 미리 만든 코드 그래프의 사용처를 설명합니다. [코드의 호출 관계를 여러 번 묻는 비용 · 공개 미리보기](https://medium.com/ai-all-in/andrej-karpathys-fix-for-llm-memory-works-on-code-too-9a9e38b18b4e)
- 영상 입력이나 대규모 저장소 문맥처럼 기본 도구에서 자주 막힌 작업을 기준으로 확장을 선택합니다. [부족한 기능만 확장하기 · 공개 미리보기](https://divadsanders.medium.com/4-skills-that-fix-95-of-claude-codes-problems-hero-claude-stack-440b6a55bd74)
- SQL 한 줄을 받는 방식에서 여러 변환과 파이프라인의 설계·품질을 함께 검토하는 방식으로 범위를 넓힌 경험입니다. [데이터 엔지니어링에서 에이전트 쓰기 · 공개 미리보기](https://code.likeagirl.io/the-secret-to-using-claude-code-to-manage-data-engineering-02961de14ea7)

## 반복 작업에는 종료 조건이 필요합니다

문서 변환을 예로 들면 ‘원본 한 개를 읽고, 결과를 저장하고, 형식을 검사한다’까지는 반복문으로 충분합니다. 형식 오류와 외부 서비스 중단에는 서로 다른 처리가 필요합니다. 재시도해도 되는 단계와 사람이 판단해야 할 단계를 먼저 나누면 도구 선택이 쉬워집니다.

- 모델 바깥에서 도구 접근, 권한, 재시도와 종료를 관리하는 소프트웨어를 구체적인 예로 소개합니다. [하네스라는 용어의 뜻 · 공개 미리보기](https://generativeai.pub/8-new-ai-terms-you-should-know-to-be-ahead-of-90-of-people-b898cc0ebd1a)
- 언제 시작하는지, 어느 상태를 저장하는지, 어떻게 결과를 검증하는지부터 차례로 정합니다. [트리거와 종료 조건을 갖춘 루프 · 공개 미리보기](https://levelup.gitconnected.com/how-to-create-loops-with-claude-code-a-practical-guide-to-agentic-automation-6f422390a143)
- 웹훅과 모델 호출을 연결한 뒤에도 입력 검증·오류 분기·사람의 확인이 필요한 상황을 다룹니다. [n8n 자동화의 실패 처리 · 공개 미리보기](https://medium.com/@JustSnehal/10-n8n-workflows-you-should-steal-immediately-because-they-run-80-of-a-modern-business-465d7e51d7de)
- 승인, 조건 분기, 예외 처리처럼 같은 단계를 단순히 반복해서 표현하기 어려운 흐름을 예로 듭니다. [의존성이 있는 작업을 그래프로 표현하기 · 공개 미리보기](https://medium.com/@GaoDalie_AI/forget-loop-engineering-graph-engineering-is-about-this-713a9cf2e985)
- LangChain이 반복되는 호출 연결을 단순화한 배경을 돌아봅니다. 자신이 필요한 것이 호출 순서인지, 상태를 보존하는 분기인지 구분해 읽을 수 있습니다. [에이전트 프레임워크를 고르는 질문](https://medium.com/@writertripathi/langchain-and-langgraph-are-dead-so-what-to-use-4a6033621fce)
