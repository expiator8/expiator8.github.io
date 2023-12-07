---
slug: engineering-judgment-learning
title: "기술 면접과 코드 리뷰에서 드러나는 판단 근거"
date: 2026-07-09
description: "개발자 경험담에서 구현 속도, 기술 선택, 동료에게 결정을 설명하는 능력을 구분해 읽습니다."
categories: [Software]
tags: [개발 노트]
---

“정류장 도착 정보 API를 캐시하면 어떨까요?” 다루는 요청 수를 줄일 수 있다는 말에는 동의하기 쉽다. 그러나 방금 정류장을 지나간 버스가 화면에는 여전히 ‘곧 도착’으로 뜬다면, 응답이 빨라졌다는 수치만 가지고는 변경을 승인하기 어렵다. 면접 답변과 코드 리뷰 양쪽에서 이 제안을 어떻게 설명할까?

## 먼저 무엇을 공유할 수 있는지 센다

가상의 정류장 두 곳에 전광판이 각각 30개 있고, 모든 전광판이 3초마다 그 정류장의 같은 데이터를 읽는다고 하자. 원본 API를 바로 부르면 평균 초당 20회다. 정류장별로 3초 동안 응답을 공유하고 같은 시각에 들어온 갱신 요청도 하나로 합치면, 정상적으로 계속 조회되는 조건에서 원본 호출은 두 정류장을 합쳐 3초당 약 두 번이다. 이 계산에는 응답이 빠르게 도착하고 갱신에 실패하지 않는다는 가정이 들어 있다.

동료가 “갱신을 합친다는 조건은 코드 어디에 있나요?”라고 묻는다면 좋은 리뷰가 시작된다. 만료 순간에 각 전광판이 캐시를 조회한 뒤 모두 같은 원본 API를 부르는 구조라면, 평소의 낮은 평균 뒤에 동시 호출이 숨을 수 있다. 가짜 시계로 캐시를 한 번 만료시킨 뒤 같은 정류장 요청 30개를 동시에 보내고, 원본 호출 횟수를 세 본다. 합치기가 제대로 작동하면 하나가 진행되는 동안 나머지는 그 결과를 기다린다. 정류장이 다르면 한쪽의 지연이 다른 쪽을 막지 않아야 한다.

## ‘3초’에는 서로 다른 시계가 있다

10시 00분 00초에 원본이 준 응답에 차량 관측 시각은 9시 59분 40초로 들어 있었다고 하자. 10시 00분 02초에 이 값을 꺼내면 캐시에 있던 시간은 2초지만 차량 위치는 이미 22초 전이다. 승객에게 중요한 것은 마지막 관측 이후 흐른 시간이다. ‘자료가 15초 넘게 오래되면 도착 예정 문구 대신 마지막 관측 시각을 보여 준다’는 제품 조건을 합의했다면 이 요청은 두 번째 화면으로 가야 한다.

| 리뷰에서 묻는 질문 | 확인할 값 |
| --- | --- |
| 승객이 오래된 예측을 보았나? | 표시 시각에서 차량 관측 시각을 뺀 값과 오래된 데이터의 표시 방식 |
| 원본 시스템 부담이 줄었나? | 정류장별 원본 호출 수, 만료 직후 동시 호출 수 |
| 요청이 서로 기다리다 느려졌나? | 정상 응답과 원본 지연 시의 응답 시간 분포, 대기 요청 수 |

이를 면접에서 설명할 때에도 “캐시를 도입했다”보다 세 문장이 더 많은 것을 전한다. 어떤 요청이 같은지 밝히고, 원본 호출을 얼마까지 줄일 수 있는지 가정과 함께 계산한 뒤, 새로운 실패를 잡을 관찰을 하나 제시한다. 사용자별 접근성 설정까지 원본 응답에 들어간다면 공유할 수 있는 것은 공통 차량 정보까지다. 이 조건 하나가 바뀌면 캐시 키나 데이터를 조립하는 위치도 다시 결정해야 한다. [Google SRE의 사용자 관점 모니터링과 지연 분포](https://sre.google/sre-book/monitoring-distributed-systems/)

## 더 읽기

- [여러 기술 면접에서 발견한 차이](https://blog.stackademic.com/i-got-laid-off-and-did-11-technical-interviews-in-60-days-here-is-the-pattern-nobody-tells-you-1bc2d2ca6097)은 코딩·설계·행동 면접에서 받은 서로 다른 평가, [시스템 설계 면접에서 놓친 요구 · 공개 부분](https://medium.com/@kakamber07/senior-developers-are-becoming-the-new-juniors-and-no-ones-ready-7aad68260584)은 확장성 답변이 원래 요구를 놓치는 경우, [기술을 실제 작업에 옮기는 학습법](https://medium.com/womenintechnology/how-i-learn-new-technical-skills-fast-81f8275efe48)은 작은 과제를 끝내며 배우는 경험을 다룬다.
- [소프트웨어 팀의 기술적 의사결정](https://medium.com/@jankammerath/fake-it-until-you-break-it-the-end-of-non-technical-managers-in-software-engineering-dawns-271f42b66f39)은 관리자와 기술 제약을 논의하는 문제, [코드 검토에 쏠린 시니어 업무](https://blog.stackademic.com/my-best-senior-engineer-quit-last-month-her-exit-interview-was-scheduled-for-forty-minutes-5f2e1d29180d)는 코드 생성 이후 늘어난 검토 부담, [숙련 개발자가 맡아 온 일 · 공개 부분](https://medium.com/realworld-ai-use-cases/senior-developers-the-world-owes-you-an-apology-514f6ee92101)는 숙련자가 계속 맡는 판단을 조명한다.
- [기술 직무와 역량 수요에 대한 칼럼 · 공개 부분](https://medium.com/write-a-catalyst/over-126-000-tech-jobs-gone-in-2025-heres-exactly-which-skills-are-now-untouchable-1ecfce1b80dc)은 직무 수요, [채용 담당자와 나눈 개발 역량 이야기 · 공개 부분](https://medium.com/write-a-catalyst/an-honest-recruiter-told-me-why-average-developers-are-slowly-disappearing-85a015d65d56)은 이력서에서 읽히는 역량, [개발자의 역할에 대한 전망 · 공개 부분](https://javascript.plainenglish.io/software-developers-will-be-thriving-in-5-years-despite-what-your-youtube-feed-says-4898d4af4663)은 개발자 역할에 대한 전망, [코딩을 배울 이유에 대한 현업자의 질문 · 공개 부분](https://medium.com/data-science-collective/should-you-still-learn-to-code-in-2026-034685e17707)는 도구를 쓰면서 무엇을 배울지에 관한 개인적 관점이다.
