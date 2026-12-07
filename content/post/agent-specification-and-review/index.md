---
slug: agent-specification-and-review
title: "AI와 개발할 때 명세를 어디에 둘까"
date: 2026-07-09
description: "작업 시작 전 합의, 실행 중 변경, 완료 후 검증에 쓰이는 문서의 역할을 비교합니다."
categories: [Software]
tags: [개발 노트]
---


비밀번호 재설정 기능을 맡길 때 “작동하게 만들어 줘”보다 “만료된 링크를 두 번째로 열면 어떤 화면을 보는가”가 구현과 검토에 도움이 됩니다. 명세를 얼마나 길게 쓸지보다 그 문장으로 어떤 결과를 판정할 수 있는지가 중요합니다.

## 구현을 시작하는 조건

결과가 그럴듯해도 기대한 동작과 어긋난 경험에서 사전 명세가 출발했다고 설명합니다. 요구사항을 일찍 고정할 때 뒤늦게 발견한 제약을 어떻게 반영할지도 질문하게 됩니다. [명세 주도 개발의 한계 · 공개 부분](https://medium.com/activated-thinker/the-method-that-replaces-spec-driven-development-idsd-66e921f6cdf7)

설치 직후 프롬프트에서 진행을 멈추는 방식과 요구사항·추적표·구조도까지 남기는 방식을 비교합니다. 변경 영향과 필요한 증거의 수준에 맞춰 산출물의 양을 정할 수 있습니다. [명세 프레임워크 비교 · 공개 부분](https://medium.com/@wasowski.jarek/comparing-15-spec-driven-development-frameworks-sdd-c052df529274)

프로젝트에 들어온 에이전트가 알아야 할 제약과 코드베이스의 공통 정보를 한 문서에 둡니다. 특정 작업 한 번에만 쓰는 요구와 상시 적용할 내용을 구분합니다. [CLAUDE.md의 프로젝트 지침 · 공개 부분](https://uxplanet.org/claude-md-best-practices-1ef4f861ce7c)

스크럼과 칸반에서 어떤 계약이 갖춰져야 구현을 시작할 수 있을지 논합니다. 진행 중 발견한 제약도 같은 명세에서 갱신할 수 있어야 합니다. [스크럼·칸반에서 명세를 두는 위치 · 공개 부분](https://levelup.gitconnected.com/spec-driven-development-in-scrum-and-kanban-where-the-spec-actually-lives-b4cc7025d971)

이미 요구사항 문서가 있어도 모델이 따를 작업 명세와 검증 기준으로 이어지는지 확인한 경험을 다룹니다. 문서와 완료 조건을 함께 읽을 수 있는 경로가 필요합니다. [Claude Code와 명세 기반 작업](https://heeki.medium.com/using-spec-driven-development-with-claude-code-4a1ebe5d9f29)

## 생성된 변경을 검토하기

테스트가 통과한 리팩터링에서 기존 널 검사가 사라진 것을 뒤늦게 발견한 회고입니다. 결과가 비슷해 보여도 삭제된 조건마다 어떤 입력을 다뤘는지 확인하는 편이 좋습니다. [검토에서 빠진 널 검사 · 공개 부분](https://levelup.gitconnected.com/ai-isnt-replacing-developers-it-s-doing-something-worse-2d18fb595362)

프로토타입을 손질할 수 있었던 배경으로 저자의 프런트엔드 경험이 등장합니다. 아이디어를 뽑는 속도와 생성된 결과를 평가하거나 수정하는 능력을 따로 생각할 수 있습니다. [빠른 프로토타입과 제품 코드 · 공개 부분](https://michalmalewicz.medium.com/you-only-have-weeks-left-to-vibe-code-09a89c3d3f9b)

에이전트가 복잡한 부분은 풀면서 단순한 곳에서 놓칠 수 있다는 관찰입니다. 생성된 변경은 팀의 기존 테스트와 인터페이스 계약에 다시 대조합니다. [AI 출력과 소프트웨어 기본기](https://ai.gopubby.com/code-is-not-cheap-how-to-multiply-your-ais-output-with-software-fundamentals-40fff5a00f9f)

새 프레임워크를 모두 따라가기보다 여러 제품에서 되풀이되는 기본 개념을 먼저 익히자는 글입니다. 실행 결과를 관찰하고 잘못된 행동을 되돌릴 수 있는지 각 도구에 같은 질문을 던질 수 있습니다. [도구를 넘어서는 에이전트 개념 · 공개 부분](https://medium.com/lets-code-future/30-core-agentic-engineering-concepts-every-developer-should-know-5066b3117f69)
