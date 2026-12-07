---
slug: software-review-and-evidence
title: "코드 리뷰에서 어떤 증거를 요구할까"
date: 2026-12-04
description: "AI가 만든 변경과 사람이 만든 변경 모두에 적용할 수 있는 리뷰 질문을 재현성, 책임, 이력으로 정리합니다."
categories: ["Software"]
tags: ["개발 노트"]
---

메시지를 처리하는 함수를 고쳤더니 표본 하나에서 처리량이 크게 늘었습니다. 그 표본에는 중복 메시지도, 처리 중 연결이 끊기는 경우도 없습니다. ‘빠르게 끝났다’에서 ‘안전하게 합칠 수 있다’로 넘어가려면 변경이 보존해야 하는 동작을 먼저 표현해야 합니다.

## 통과한 테스트가 놓친 입력

처리량과 함께 보낸 개수, 받은 개수, 중복과 누락을 셉니다. 또 작은 정적 데이터로 확인한 결과는 실제 업데이트가 겹치는 경우와 구분합니다. 같은 구현도 어떤 입력 집합과 기대값을 주느냐에 따라 전혀 다른 성적표를 받습니다.

- 서로 다른 검사에서 속도 향상과 메시지 유실이 각각 발견된 사례를 들어 어느 성질을 측정했는지 되묻습니다. [빠르지만 메시지를 잃은 재작성 · 공개 미리보기](https://levelup.gitconnected.com/i-barely-read-my-ais-code-anymore-here-s-what-i-check-instead-d0ca8e4573af)
- 정해진 입력의 호환성 검사와 새 입력을 만들어 보는 검사가 서로 다른 결함을 찾는다는 사례입니다. [데이터베이스 호환성 테스트의 빈틈 · 공개 미리보기](https://canartuc.medium.com/40-years-built-this-database-ai-copied-it-46-000-tests-passed-one-query-broke-it-7c8e308f5d84)
- 주말 동안 만든 서비스가 정식 공개 때 데이터베이스 문제를 겪은 경험을 소개합니다. 데모에서 쓰지 않은 동시 요청을 직접 모델링해 볼 계기가 됩니다. [빠르게 만든 MVP의 데이터 처리 · 공개 미리보기](https://levelup.gitconnected.com/the-vibe-coding-trap-why-ai-generated-mvps-are-quietly-bankrupting-early-stage-startups-f6d06065348e)
- 작동하는 시제품을 만드는 일에서 운영 가능한 소프트웨어를 전달하는 일로 넘어가는 기준으로 검증을 제시합니다. [개발 수명 주기에 검증을 넣는 방법 · 공개 미리보기](https://medium.com/data-science-collective/googles-new-sdlc-guide-draws-a-hard-line-between-vibe-coding-and-agentic-engineering-29ee5514c48c)
- 코드를 만드는 속도가 사람이 읽는 속도보다 빠를 때 리뷰를 어떻게 설계할지 묻는 의견 글입니다. [생성 속도와 검토 속도의 차이 · 공개 미리보기](https://medium.com/@lordmoma/stop-reading-the-code-94ec2d9c7bfa)
- 언어 수준의 타입이나 계약을 검사하는 컴파일러와 코드를 생성하는 도구가 맡는 일을 비교합니다. [컴파일러가 확인할 수 있는 성질 · 공개 미리보기](https://aiadvances.org/this-changes-everything-you-thought-about-ai-coding-03f9f295eef3)
- 대규모 오픈소스의 유지보수 경험을 다룬 칼럼입니다. 변경을 읽는 사람과 해당 하위 시스템을 책임질 사람의 역할을 생각해 볼 수 있습니다. [유지보수자가 코드 품질을 판단하는 맥락 · 공개 미리보기](https://levelup.gitconnected.com/linus-torvalds-said-the-quiet-part-out-loud-about-ai-and-code-quality-934b2d4be398)

## 읽기 좋은 코드와 리뷰 책임

리뷰 의견을 남길 때는 다음 개발자가 어느 입력이나 상태를 잘못 이해할지 적어 봅니다. 승인자 수를 늘리는 것만으로는 어떤 사람이 데이터 손실 가능성을 검토했는지 알 수 없습니다.

- 표면적으로 깔끔해진 변경이 실제 코드의 이해에도 도움이 되는지 묻습니다. [클린 코드 원칙이 맞지 않는 순간 · 공개 미리보기](https://medium.com/codeelevation/7-clean-code-truths-that-look-wrong-until-you-gain-experience-c0b3734c6ded)
- 시간이 지난 뒤 읽어도 대상을 알아볼 수 있게 변수와 함수의 축약 이름을 역할 이름으로 바꾸는 예를 보여줍니다. [클린 코드의 가독성 원칙 · 공개 미리보기](https://medium.com/skillstuff/10-clean-code-rules-i-never-break-d71351868a6e)
- 두 리뷰어가 상대방이 살폈으리라 믿었던 사례를 통해 확인할 범위를 드러내는 방식을 생각하게 합니다. [승인자가 둘인데 버그가 통과한 이유 · 공개 미리보기](https://medium.com/javarevisited/10-popular-code-review-practices-that-are-actually-toxic-fc5ad8f0f8c6)
- 타입으로 이미 알 수 있는 내용보다 현재 단계에서 이 목록이 왜 필요한지를 이름으로 표현하는 사례입니다. [변수 이름에 남겨야 할 정보 · 공개 미리보기](https://medium.com/javarevisited/10-proven-clean-code-truths-i-know-that-are-best-as-a-senior-developer-14e753309f15)
- 시니어가 어떤 변경을 요청했는지와 그 배경을 따라가며, 문법상 올바른 코드가 운영에서 보이는 행동을 살펴봅니다. [리뷰 코멘트에서 배운 구현 패턴 · 공개 미리보기](https://medium.com/futura-creative/5-coding-patterns-i-quietly-stole-from-senior-developers-757c9586c17d)
- PR에 변경을 담는 방식, 과거 변경을 추적하는 방법, 기본 브랜치 보호를 한 흐름으로 연결합니다. [Git 이력을 나중의 조사에 쓰기](https://medium.com/@rupalsinghal/i-used-git-wrong-for-years-634cb758ac9e)

## 오래 걸리는 일이 무엇인지 먼저 봅니다

요청이 들어온 날부터 배포까지의 시간을 코드 작성, 의사결정 대기, 리뷰, 검증으로 나눠 기록합니다. 그래야 작성 시간을 줄였을 때 전체 전달 시간이 어느 정도 달라졌는지 알 수 있습니다.

- 동작하는 앱을 만드는 시간이 짧아졌을 때 엔지니어의 역할이 어떻게 바뀌는지를 실무자의 관점에서 묻습니다. [소프트웨어 엔지니어의 역할에 관한 전망 · 공개 미리보기](https://levelup.gitconnected.com/the-collapse-of-software-engineer-9796a96b8022)
- 작성자가 자신의 리뷰 대기열을 예로 들어 코드 작성 외의 판단과 조정에 쓰는 시간을 설명합니다. [엔지니어의 하루에서 코드가 차지하는 부분 · 공개 미리보기](https://medium.com/@patrickkoss/ai-cant-do-95-of-my-job-and-i-m-a-software-engineer-1c4976d6055b)
- 바쁘게 일하는 팀에서 성과가 늦어질 때 개인에게 속도를 요구하기 전에 작업 여건을 살피는 경험담입니다. [개발 속도와 조직 내 대기](https://medium.com/@jekaterina.jegoscenko/your-developers-arent-slow-your-organization-is-7a4b225af271)
- 인프라 담당자가 기술 설명을 남긴 사례로 문서, 개인 경험, 조직이 보유한 운영 지식 사이의 차이를 묻습니다. [운영 지식은 어디에 남는가 · 공개 미리보기](https://levelup.gitconnected.com/atlassian-laid-him-off-after-8-years-he-responded-by-giving-away-everything-he-knew-46ff04017019)
- 제품 정의, 테스트, 배포에 참여하는 사람이 다른 도구로 정보를 옮기는 과정에서 맥락이 흩어지는 문제를 다룹니다. [티켓과 실행 맥락을 연결하기](https://medium.com/@balajibal/the-death-of-agile-jira-and-confluence-re-architecting-software-delivery-370044e5976a)
