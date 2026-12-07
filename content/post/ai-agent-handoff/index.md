---
slug: ai-agent-handoff
title: "코딩 에이전트에게 맡긴 변경을 어떻게 인수할까?"
date: 2026-11-12
description: "작업 범위, 실행 도구, 검사 기준을 정하고 여러 세션에서 나온 변경을 검토하는 방법입니다."
categories: [Software]
tags: [개발 노트]
---

“검색을 빠르게 해 줘”라는 요청을 두 세션에 나눠 맡겼다고 가정해 봅시다. 첫 세션은 서버에 캐시를 붙였고, 두 번째 세션은 화면에서 요청을 생략했습니다. 둘을 합치자 같은 검색어를 다시 입력했을 때 바뀐 결과까지 보이지 않았습니다. 병렬로 일한 시간은 짧았지만 두 변경이 어떤 문제를 고쳤는지 설명하기 어려워졌습니다.

## 작업 설명을 인수 시험으로 바꾸기

예시에서 고치려는 문제는 **같은 검색 버튼을 처리 중에 두 번 누르면 같은 요청이 둘 나간다**는 것입니다. 완료 조건을 다음처럼 적어 전달합니다.

| 준비 및 입력 | 관찰할 결과 |
| --- | --- |
| ‘달’을 검색한 뒤 응답 전에 ‘달’로 다시 누름 | 진행 중인 동일 요청은 한 건 |
| ‘달’ 응답 전에 ‘달빛’으로 바꿔 검색 | 새 검색 요청은 전송되고 ‘달빛’ 결과가 표시됨 |
| 첫 요청이 실패한 뒤 ‘달’로 다시 누름 | 실패 표시가 남아 있어도 새 요청을 보낼 수 있음 |
| ‘달’ 검색이 성공한 뒤 서버 결과를 바꾸고 다시 검색 | 새 요청을 보내 바뀐 결과를 표시 |

첫 줄만 주면 요청 수를 줄이려고 아예 검색 결과를 계속 캐시하는 구현도 통과합니다. 세 번째 줄은 실패 뒤 재시도를, 네 번째 줄은 첫 성공 결과가 영구 캐시에 고정되는 실수를 구분합니다. 팀원이 구현하든 코딩 에이전트가 구현하든 같은 표로 인수할 수 있습니다.

## 병렬로 나눌 부분과 합칠 부분

조사 세션에는 현재 버튼에서 API 호출까지의 경로와 중복이 생기는 재현 입력만 찾게 합니다. 구현 세션에는 조사 결과와 네 가지 입력을 전달합니다. 두 세션이 같은 핸들러를 동시에 고칠 필요가 없습니다. 독립된 구현을 비교할 목적이라면 같은 기준 커밋에서 두 worktree를 만들어 서로의 변경이 관찰 결과에 섞이지 않게 할 수 있습니다. [Git worktree](https://git-scm.com/docs/git-worktree) · [Claude Code의 작업 흐름 예시](https://code.claude.com/docs/en/common-workflows)

인계 메모에는 ‘문제 해결 완료’ 대신 **어느 커밋에서 시작했는지, 수정한 경로, 직접 확인한 입력과 결과, 실행하지 못한 검사**를 적습니다. 예를 들어 “가짜 서버 응답을 보류한 상태에서 연속 클릭 두 번을 보냈고, 요청 카운터가 1이었다”는 기록은 새 세션에서도 재현할 수 있습니다. 스크린샷 하나에는 첫 요청이 끝나기 전에 두 번째 클릭이 들어갔는지가 남지 않습니다.

## 사람이 최종적으로 확인할 부분

인수하는 사람은 작업자 설명을 읽기 전에 변경된 입력 경로를 따라가고, 응답 순서 변경, 실패 뒤 재시도, 성공 뒤 재검색을 실행해 봅니다. 어떤 검사가 변경 전에는 실패하고 변경 뒤에 통과하는지 확인하면 수정의 원인을 좁힐 수 있습니다. 테스트가 가짜 네트워크만 사용했다면 실제 브라우저 동작은 별도 확인 범위로 남깁니다.

자주 되풀이하는 검사 명령은 스킬이나 저장소 지침으로 남길 수 있지만, 이번 버그의 임시 작업 상태까지 공통 지침에 넣으면 다음 일이 시작할 때부터 틀린 전제가 생깁니다. 오타 하나와 여러 컴포넌트의 동작 변경에 같은 크기의 명세를 요구할 이유도 없습니다. 인계 비용은 다른 사람이 그 결과를 독립적으로 확인하는 데 필요한 만큼이면 충분합니다.

## 함께 읽은 글

- **여러 세션에서의 협업**  [Claude Code 명령과 반복 작업 · 미리보기](https://alirezarezvani.medium.com/10-claude-code-commands-that-cut-my-dev-time-60-a-practical-guide-60036faed17f) · [여러 코딩 세션을 함께 운영하기 · 미리보기](https://medium.com/codetodeploy/how-to-run-claude-like-a-tech-lead-not-a-senior-engineer-fba295ade37d) · [AI가 코딩하는 동안 개발자가 할 일 · 미리보기](https://scottbatson.dev/what-should-programmers-do-while-the-ai-writes-code-a2ce2e6de88e) · [프롬프트와 개발 생산성 · 미리보기](https://aiadvances.org/the-top-1-of-ai-coders-barely-prompt-they-do-this-instead-0015703c6064)
- **실행 환경과 명세**  [에이전트 하네스의 구성 · 미리보기](https://levelup.gitconnected.com/agent-harness-a-no-bs-guide-8f69e3c0a3da) · [재사용할 Claude Skill 지침 · 미리보기](https://uxplanet.org/anthropic-just-revealed-3-new-rules-for-claude-skills-bf6d5ff66930) · [변경 유형별 명세 주도 개발 방식 · 미리보기](https://levelup.gitconnected.com/spec-driven-development-frameworks-a-year-later-pattern-families-measurements-and-a-choice-matrix-125bcddf1e64)
