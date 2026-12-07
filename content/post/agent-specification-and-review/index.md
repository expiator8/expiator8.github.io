---
slug: agent-specification-and-review
title: "AI와 개발할 때 명세를 어디에 둘까"
date: 2026-07-09
description: "작업 시작 전 합의, 실행 중 변경, 완료 후 검증에 쓰이는 문서의 역할을 비교합니다."
categories: [Software]
tags: [개발 노트]
---

‘대기 명단의 다음 사람에게 빈자리를 제안한다’는 요구를 코딩 에이전트에 주면, 메일 발송과 예약 확정을 한 동작으로 만들 수도 있습니다. 사용자는 메일을 읽고 거절할 수 있어야 한다고 기대할지도 모릅니다. 둘 다 “다음 사람에게 자리를 준다”는 문장과 어울립니다. **같은 입력에서 답이 갈리는 순간이 명세를 쓸 자리**입니다.

## 열어 둔 결정 하나를 실제 시각에 대입하기

독서 모임에서 한 자리가 났습니다. 운영자는 14시 정각까지 첫 대기자에게 수락 기회를 주고 싶습니다. 그렇다면 정확히 14시 00분 00초에 들어온 수락은 어떻게 할까요? 다음은 이 모임이 채택한 예시 규칙입니다. 서버가 받은 시각이 기한보다 **이른** 요청만 유효하게 보고, 신청자 화면을 열어 둔 시각은 사용하지 않습니다.

|제안 상태|서버 수신 시각|요청 후 기대하는 기록|
|---|---|---|
|수락 가능, 기한 14시|13:59:59|첫 대기자의 예약 한 건|
|수락 가능, 기한 14시|14:00:00|수락 거절, 예약 0건|
|위 첫 행의 수락이 이미 완료됨|같은 사용자가 재전송|같은 예약 확인, 추가 예약 0건|

첫 행만 명세에 적으면 코드의 `<`와 `<=` 가운데 무엇이 맞는지 리뷰하기 어렵습니다. 마지막 행은 성공 응답을 보지 못해 사용자가 다시 눌렀을 때의 약속입니다. 거절된 사람에게 어떤 안내를 보낼지 결정하지 않았다면 표 아래에 질문으로 남깁니다. 코드 생성기가 그 답까지 임의로 정하지 않도록 하기 위해서입니다.

기한을 정했다고 좌석의 다음 주인까지 결정된 것은 아닙니다. 14시 정각에 첫 신청자의 수락을 거절한 뒤, 두 번째 신청자에게 새 제안을 즉시 보낼까요, 운영자의 확인을 기다릴까요? 운영자가 다음 선택을 정하면 그때 두 번째 사람의 화면과 남은 좌석 수를 기대 결과에 적습니다. 이 결정이 열려 있는 동안에는 첫 신청자의 기한만 구현하고 다음 사람의 예약이 저절로 생기지 않는지 확인할 수 있습니다.

## 명세가 변경을 따라다니게 하기

이 표는 해당 기능의 요구사항과 함께 두고, 구현 PR에서 변경한 행을 가리킵니다. 모든 작업에 적용되는 프로젝트 문서에는 공통으로 쓰는 검사 명령과 테스트 데이터 위치를 둡니다. 기한이 두 시간으로 바뀔 때 프로젝트 문서, 프롬프트, 화면 설명에서 각각 다른 값을 찾아 고쳐야 한다면 규칙의 원본이 너무 많습니다.

![GitHub Spec Kit의 초기 데모에서 /spe를 입력하자 Claude Code가 명세를 만드는 /specify와 구현을 계획하는 /plan의 용도를 표시한 화면](/img/development-notes/spec-kit-command-choices.png)

*GitHub Spec Kit의 초기 시연에서 명령 선택 부분을 발췌했습니다. 당시의 `/specify`는 기능 명세와 브랜치를 만들고, `/plan`은 그 명세의 구현 계획을 세웁니다. 좌석 사례에서 ‘14시 정각에는 거절한다’는 앞 단계에서 정할 결과이고, 요청을 받았을 때 어느 시계를 참조할지는 다음 단계에서 결정할 구현입니다. [프로젝트의 원본 시연](https://github.com/github/spec-kit/blob/a7b439174f1cbd773cea7011dfe40e248965005e/media/bootstrap-claude-code.gif) · [MIT 라이선스](/img/development-notes/spec-kit-MIT.txt)*

표의 각 행을 인수 조건으로 옮길 때는 준비한 제안, 사용자의 요청, 결과로 남은 예약 수를 기록합니다. Cucumber의 Given–When–Then도 이런 순서로 선행 상태, 사건, 관찰 가능한 결과를 나눕니다. 프레임워크를 쓰지 않는 팀은 같은 행을 일반 테스트로 표현하면 됩니다. [Gherkin 시나리오 문법](https://cucumber.io/docs/gherkin/reference/)

## 리뷰에서는 반대 입력을 넣어 보기

에이전트가 테스트 세 개까지 작성해 왔다고 합시다. 리뷰어는 예제 시각을 다른 날의 14시로 옮기고 기한 직전, 정각, 재전송의 결과를 다시 봅니다. 생성된 테스트가 코드와 똑같이 잘못된 비교식을 복사했다면 경계값을 바꿔도 실패를 찾지 못합니다. 기대값의 출처는 테스트를 만든 모델이 아니라 운영자가 합의한 표여야 합니다.

오타 수정마다 이 정도의 명세를 쓸 필요는 없습니다. 이 예에서 표 한 장이 값을 하는 이유는 경계의 한 초가 두 사람 중 누가 좌석을 얻는지를 바꾸기 때문입니다.

실행 기록에는 에이전트가 명세를 읽고 테스트를 몇 번 돌렸는지 남습니다. 세 번의 요청이 모두 성공했다고 보고해도, 수락 재전송 뒤 실제 예약이 두 건이라면 표의 마지막 행은 실패입니다. 검토자는 테스트 명령의 실행 횟수와 함께 각 입력 뒤 조회한 예약 수를 봅니다. 그래야 작업량이 늘어난 것이 규칙을 지킨 것으로 집계되지 않습니다.

## 더 읽기

실제 코드 작업에 명세를 연결한 기록은 [Claude Code와 명세 기반 작업](https://heeki.medium.com/using-spec-driven-development-with-claude-code-4a1ebe5d9f29)에 있습니다. 시작 조건을 합의하는 방식은 [스크럼·칸반에서 명세를 두는 위치 · 공개 부분](https://levelup.gitconnected.com/spec-driven-development-in-scrum-and-kanban-where-the-spec-actually-lives-b4cc7025d971)과 [명세 주도 개발의 한계 · 저자 공유 전문](https://medium.com/activated-thinker/the-method-that-replaces-spec-driven-development-idsd-66e921f6cdf7), 문서의 규모를 결정하는 기준은 [명세 프레임워크 비교 · 공개 부분](https://medium.com/@wasowski.jarek/comparing-15-spec-driven-development-frameworks-sdd-c052df529274)과 [CLAUDE.md의 프로젝트 지침 · 공개 부분](https://uxplanet.org/claude-md-best-practices-1ef4f861ce7c)에서 비교할 수 있습니다.

구현 후 삭제된 조건을 찾는 리뷰에는 [검토에서 빠진 널 검사 · 공개 부분](https://levelup.gitconnected.com/ai-isnt-replacing-developers-it-s-doing-something-worse-2d18fb595362)와 [AI 출력과 소프트웨어 기본기](https://ai.gopubby.com/code-is-not-cheap-how-to-multiply-your-ais-output-with-software-fundamentals-40fff5a00f9f)가 어울립니다. 빠른 시제품을 완성된 제품과 구별하는 관점은 [빠른 프로토타입과 제품 코드 · 공개 부분](https://michalmalewicz.medium.com/you-only-have-weeks-left-to-vibe-code-09a89c3d3f9b)에 담겨 있습니다. [도구를 넘어서는 에이전트 개념 · 확인한 부분](https://medium.com/lets-code-future/30-core-agentic-engineering-concepts-every-developer-should-know-5066b3117f69)에서는 작업량을 보여 주는 지표와 확인된 결과를 가르는 대목을 읽을 수 있습니다.
