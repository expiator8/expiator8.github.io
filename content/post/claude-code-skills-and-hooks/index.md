---
slug: claude-code-skills-and-hooks
title: "코딩 도우미에 반복 작업을 맡기는 세 가지 위치"
date: 2026-04-16
description: "재사용할 지침, 특정 시점의 검사, 세션 사이에 전달할 기록을 구분합니다."
categories: [Software]
tags: [개발 노트]
---


매번 같은 설명을 입력한다면 무엇을 언제 다시 쓰려는지 먼저 살펴봅니다. 작업을 시작할 때만 읽을 설명, 파일을 저장할 때마다 실행할 검사, 다음날에도 유지할 결정은 다른 곳에 두는 편이 낫습니다.

## 지침, 실행 시점, 기억

정해진 작업을 반복할 때 필요한 절차를 스킬로 만들고 호출 범위와 위치를 정할 수 있습니다. 글쓰기와 코드 점검처럼 준비물이 다른 작업은 각각의 절차에서 필요한 자료만 읽습니다. [Claude Code의 스킬 문서](https://code.claude.com/docs/ko/skills)

정해진 시점마다 실행해야 하는 포맷 검사나 알림은 라이프사이클 이벤트에 연결할 수 있습니다. 훅의 성공 여부와 모델이 작업을 판단한 결과를 따로 확인합니다. [Claude Code의 훅 문서](https://code.claude.com/docs/ko/hooks-guide)

공개 사용기는 이전에 논의한 호스팅 조건을 다음 대화에서 다시 설명하는 문제를 외부 메모리 도구로 풀었습니다. 남길 결정과 다시 읽을 필요가 없는 대화 기록을 나누는 출발점입니다. [세션을 넘기는 메모리 사례](https://www.reddit.com/r/ClaudeAI/comments/1mdfxtb/how_i_solved_the_biggest_problem_with_claude_lack/)

반복적인 도입 문구까지 출력 비용에 들어간다는 관찰입니다. 한 작업을 같은 입력으로 반복하고 수정의 정확도와 답변 길이를 함께 비교해야 자신의 환경에서 효과를 알 수 있습니다. [출력 토큰을 줄인 실험 · 공개 부분](https://medium.com/vibe-coding/i-cut-claude-codes-output-tokens-by-75-why-did-nobody-tell-me-3275138852e2)

## 안내서와 실행 환경

모델을 로컬 GPU에서 구동하고 익숙한 코딩 인터페이스와 연결한 사용기입니다. 같은 화면을 쓰더라도 추론을 담당하는 모델과 필요한 하드웨어는 달라질 수 있습니다. [Gemma를 코딩 도우미에 연결한 실험 · 공개 부분](https://medium.com/@joe.njenga/i-tried-gemma-4-on-claude-code-and-found-new-free-google-coding-beast-6d0995ba8645)

모델군을 살펴보는 글로, 특정 연결 도구의 사용기와 구분해서 읽을 수 있습니다. 목적에 맞는 변형과 실행 조건을 확인하는 출발점입니다. [Gemma 모델 구성 소개 · 공개 부분](https://medium.com/ai-software-engineer/gemma-4-google-just-released-an-open-source-ai-model-for-developers-9358c440b084)

개인 서버에 에이전트를 올려 컴퓨터 작업을 맡긴 사용기입니다. 대화를 생성하는 기능과 외부 도구가 실제로 변경을 수행하는 기능을 구분해 읽을 수 있습니다. [VPS의 개인 작업 에이전트 · 공개 부분](https://medium.com/write-a-catalyst/what-apple-and-google-couldnt-build-one-developer-made-with-clawdbot-b94125633790)

한 저자의 Claude Code 실험 글을 주제별로 찾아볼 수 있는 모음입니다. 개별 실험의 조건과 결과는 각 글에서 확인합니다. [Claude Code 글 모음](https://medium.com/@joe.njenga/list/claude-code-bd02c285e37f)

기능별 튜토리얼과 실행 절차를 모은 연재입니다. 공식 문서로 기능의 동작을 확인하고 특정 작업을 다룬 회차에서 구성 예를 찾아볼 수 있습니다. [Claude Code 뉴스레터](https://newsletter.claudecodemasterclass.com/)

개발자가 실제로 구독하는 도구를 다룬 글은 원문 본문을 확인할 수 없어 읽을거리로만 남깁니다. [개발자의 구독 도구 사용기](https://jacob.blog/the-5-paid-subscriptions-i-actually-use-in-2026-as-a-staff-software-engineer-b4261c2e1012)
