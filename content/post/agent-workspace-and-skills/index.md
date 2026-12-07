---
slug: agent-workspace-and-skills
title: "코딩 에이전트를 위한 작업 폴더와 스킬 설계"
date: 2026-08-26
description: "자료 보관, 재사용할 절차, 도구 호출을 나누어 에이전트가 실제로 다룰 대상을 명확히 합니다."
categories: [Software]
tags: [개발 노트]
---

에이전트에게 수요일 야간 개장 안내문을 다시 만들게 했더니 지난달의 폐관 시간이 돌아왔습니다. 새 자료와 옛 자료 모두에 ‘야간 개장’이라는 말이 있어 둘 다 검색됐기 때문입니다. 다음 달 담당자가 같은 일을 맡아도 최신 시간을 고르게 하려면, 어느 파일이 유효한지를 어디에 적어야 할까요?

## 날짜가 바뀌는 자료와 오래 쓰는 절차

달마다 바뀌는 값은 자료 파일과 호별 입력 목록에 두고, 다음 호에도 쓸 절차만 스킬에 둡니다. 가상의 전시 안내문으로 살펴보겠습니다. 첫 공지에는 수요일 폐관 시간이 17시, 정정 공지에는 18시로 적혀 있습니다. 옛 공지를 지우면 당시 나간 안내문을 설명할 수 없습니다. 그렇다고 파일 수정 시각으로 최신 공지를 고르면, 지난주에 오타만 고친 옛 공지가 앞설 수 있습니다. 그래서 발행자가 승인한 판본을 입력 목록에 직접 지정합니다.

| 파일 | 내용 | 안내문을 만들 때의 쓰임 |
| --- | --- | --- |
| `sources/hours-r1.md` | 수요일 17시 폐관 | 지난 판본을 확인할 때 읽습니다 |
| `sources/hours-r2.md` | 9월 1일부터 수요일 18시 폐관 | 9월호의 개관 시간 출처 |
| `issues/september.md` | 적용 기간, 시간표 판본, 사진 번호 | 이번 호에 필요한 자료를 고릅니다 |
| `outputs/september.md` | 독자에게 보일 안내문 | 검토를 거친 결과를 같은 자리에 씁니다 |

9월호 입력 목록인 `issues/september.md`에는 `hours = sources/hours-r2.md`를 적습니다. 발행일과 적용일이 달라 8월 방문자용 문서를 만들 때는 그 문서의 목록에 옛 시간표를 지정하면 됩니다. 스킬(skill)은 에이전트가 필요할 때 불러 쓰는 작업 절차 문서입니다. 여기에는 달마다 바뀌는 ‘18시’를 넣을 이유가 없습니다. ‘대상 호의 목록에서 시간표를 읽고, 요일과 시간을 옮긴 뒤 원문의 같은 줄과 대조한다’처럼 다음 호에도 쓸 수 있는 절차를 적습니다. 매번 읽는 지침, 필요할 때 꺼내 쓰는 스킬, 이번 실행의 기록을 나눠 두는 원칙은 [코딩 도우미에 반복 작업을 맡기는 세 가지 위치](/p/claude-code-skills-and-hooks/)에 정리했습니다.

![Tolaria에서 연 마크다운 파일의 머리말. Published 상태와 날짜 아래 Readings 항목에 참고 자료 두 개가 파일 링크로 적혀 있다.](/img/development-notes/tolaria-markdown-properties.png)

*로컬 우선 노트 앱 Tolaria의 공식 사용 화면에서는 `Status`, `Date`, `Readings`가 파일 맨 앞에 적혀 있습니다. 사람과 에이전트가 같은 파일을 읽으면 게시 상태와 참고한 문서 두 개를 함께 볼 수 있습니다. 전시 안내문에는 이와 별도로 ‘언제부터 적용하는 시간표인가’가 필요합니다. 화면의 게시 날짜만으로는 그 답을 알 수 없습니다. [Tolaria 원본 화면](https://github.com/refactoringhq/tolaria/blob/ed3ded4714cdc597b1a893354c2c5dc3e490abcd/site/public/landing/yaml%20frontmatter.png) · [AGPL 3.0 라이선스](/img/development-notes/tolaria-AGPL-3.0.txt)*

## 사진 한 장이 빠졌을 때 어디까지 만들까

자료 하나가 빠졌으면 확인된 부분까지만 만들고, 빠진 부분은 질문으로 남깁니다. 시간표와 사진 12번을 받아 작업을 시작했다고 해 봅시다. 먼저 대상 호와 시간표의 적용 기간이 겹치는지 보고, 본문에 ‘수요일은 오후 6시에 문을 닫습니다’라고 씁니다. 그런데 사진 목록에서 12번의 설명은 찾았지만 반드시 표기해야 하는 촬영자명이 비어 있습니다. 이때는 시간표까지 완성한 초안을 남기고 사진은 보류합니다. 검토자에게는 ‘9월호 사진 12번의 촬영자명 필요’라는 질문 한 건이 갑니다. 촬영자를 모른 채 이름을 추측해 쓴 문장은 발행본에 들어가지 않습니다.

담당자가 사진 목록을 보충하면 같은 입력으로 다시 만듭니다. 이때 기존 출력에 새 안내문을 덧붙이면 시간표가 두 번 들어갑니다. 그래서 해당 호의 생성 구역을 통째로 다시 쓰거나, 사람이 직접 고쳐야 하는 인사말을 별도 파일로 분리해 마지막에 합칩니다. 검수할 때는 세 군데를 봅니다. 수요일 시간이 한 번만 나오는지, 사진 바로 아래에 입력 목록의 촬영자명이 붙는지, 8월호 결과가 그대로인지입니다.

절차가 단순한 동안에는 입력 목록과 짧은 지침 한 장으로 충분합니다. 사진마다 표기 조건이 달라질 때만 유형별 지침을 따로 열게 합니다. 그러면 에이전트가 처리할 맥락의 양이 줄고, 어느 지침 때문에 결과가 달라졌는지도 추적하기 쉽습니다. [Anthropic의 스킬 작성 지침](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

안내문이 여러 해 쌓여 검색을 붙일 때도 같은 원리가 적용됩니다. 검색이 정정 공지의 제목을 찾았다는 기록만으로는 18시가 초안에 전달됐다고 할 수 없습니다. 옛 공지와 정정 공지는 같은 전시의 야간 개장을 다루므로, 뜻이 비슷한 문서를 찾는 유사도 검색에서 둘 다 높은 순위에 오를 수 있습니다. 그러니 9월호 입력 목록에 적힌 판본이 생성 단계로 넘어갔는지, 그 자료에 수요일 시간이 어떻게 적혀 있는지 확인합니다. 입력에 옛 판본만 있는데 모델에게 더 단정적으로 쓰게 하면, 17시라는 같은 오답을 자신 있게 반복할 뿐입니다.

결국 어느 판본이 유효한지는 검색 순위나 파일 수정 시각이 아니라 호별 입력 목록에 적습니다. 스킬에는 그 목록을 읽고 원문과 대조하는 절차만 남깁니다. 그래야 다음 달 담당자와 에이전트가 같은 기준으로 최신 시간을 고릅니다.

## 더 읽기

- 폴더와 출처를 공유하는 방식은 [작업 공간의 파일명과 폴더 · 공개 부분](https://medium.com/artificial-corner/if-you-use-claude-you-need-this-simple-folder-system-f4f89137cf94), [로컬 우선 노트 앱의 자료 구조](https://kurtis-redux.medium.com/tolaria-the-local-first-open-source-note-app-that-blends-the-best-of-obsidian-and-notion-82a090bc9672), [NotebookLM과 실행 가능한 결과물](https://medium.com/@mubashirburfat4/notebooklm-just-got-its-biggest-upgrade-ever-heres-what-s-actually-worth-your-time-1997aa4d7dda)에서 더 볼 수 있습니다. 각각 파일명으로 기준 판본을 찾는 문제, 사람이 쓰는 노트와 로컬 파일의 관계, 원자료에서 여러 결과물을 만드는 경우를 다룹니다.
- 반복할 일을 스킬로 묶는 사례는 입력을 고정한 실험 [같은 입력에 스킬을 적용한 사례 · 공개 부분](https://medium.com/artificial-corner/i-tried-100-claude-skills-these-are-the-best-047f0db71764), 직무별 반복 작업 [직접 만든 스킬 사례 · 공개 부분](https://medium.com/artificial-corner/we-built-70-claude-skills-these-are-the-best-f68034e32dbb), 실행 도구가 필요한 사례 [Claude Code용 스킬 실험 · 공개 부분](https://medium.com/artificial-corner/i-tried-33-claude-code-skills-these-are-the-best-daf8caf92a2a)에 있습니다.
- 작업 순서를 고정할 수 있는지는 [Deep Agents와 실행 단계](https://pub.towardsai.net/langchain-just-released-deep-agents-and-it-changes-how-you-build-ai-systems-cc2371b04714), 관리형 도구와 직접 맡을 실행 책임은 [관리형 에이전트와 직접 운영할 계층](https://medium.com/data-science-collective/anthropic-just-shipped-three-of-the-five-harness-layers-for-managed-agent-and-the-other-two-are-on-14979cb4cf00)에서 살펴볼 수 있습니다. 파일이 길어질 때 입력 단위와 예측 모델의 기초를 설명하는 글은 [토큰과 모델 입력 · 저자 공유 전문](https://pub.towardsai.net/if-you-understand-these-5-ai-terms-youre-ahead-of-90-of-people-c7622d353319), [신경망에서 시작하는 AI 개념 · 저자 공유 전문](https://medium.com/lets-code-future/20-most-important-ai-concepts-explained-in-just-20-minute-b7dd3ad2b506)입니다.
