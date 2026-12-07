---
slug: monorepo-task-inputs
title: "패키지 하나를 고쳤을 때 모노레포는 무엇을 다시 빌드할까?"
date: 2026-02-11
description: "의존성 그래프와 작업 그래프를 나누고, 같은 변경으로 pnpm·Nx·Turborepo의 역할을 비교합니다."
categories: [Software]
tags: [개발 노트]
---

공용 날짜 포맷터와 달력 앱, 두 패키지가 있다고 합시다. 달력만 수정한 커밋과 포맷터의 반환 형식을 바꾼 커밋에서 같은 명령을 실행해 봅니다. 원하는 결과는 달력의 검사가 매번 통과하면서도 변경과 무관한 작업을 매번 반복하지 않는 것입니다.

## 설치 순서와 실행 순서

패키지 그래프에는 달력이 포맷터를 사용한다는 관계가 있습니다. 작업 그래프에는 달력을 검사하기 전에 포맷터의 빌드 산출물이 필요한지까지 표현합니다. 소스 코드를 직접 읽어 검사하는 구조라면 두 작업을 동시에 실행할 수도 있습니다. ekino의 비교 연재 첫 글도 빌드 도구의 역할과 저장소 안 작업을 조정하는 역할을 나누고, 이 관계를 그래프로 설명합니다. [연재 1편 · 의존성과 작업 그래프](https://medium.com/ekino-france/monorepo-insights-nx-pnpm-and-turborepo-1-4-cf7e792a87da)

pnpm workspace를 쓰면 로컬 패키지를 서로 연결하고 묶어서 실행할 수 있습니다. 네 번째 글은 이 토대에 Vite, Vitest, ESLint를 조합하는 경우를 살핍니다. 한 앱과 공용 패키지 정도라면 먼저 이 방식으로 실제 빌드와 검사를 재현해 볼 수 있습니다. [연재 4편 · pnpm workspace 조합](https://medium.com/ekino-france/monorepo-insights-nx-turborepo-and-pnpm-4-4-96a3fb363cf4)

## 무엇이 캐시를 무효화하는가

Nx 편은 프로젝트 관계에서 실행할 작업을 도출하는 과정, 로컬 데몬, 다른 환경에서 이전 작업 결과를 재사용하는 원격 캐시를 다룹니다. 같은 결과를 다시 쓰는 것과 서로 다른 작업을 여러 실행기에 나누는 것은 효과를 측정하는 방법도 다릅니다. [연재 2편 · Nx와 분산 실행](https://medium.com/ekino-france/monorepo-insights-nx-pnpm-and-turborepo-2-4-e6d5837570ad)

Turborepo 편은 패키지·작업 그래프에 로컬과 원격 캐시를 연결합니다. 예를 들어 빌드 결과에 영향을 주는 공개 환경값을 바꿨다면 소스가 같아도 결과가 달라야 합니다. 입력을 하나씩 바꾸고 재실행 여부와 실제 출력물을 함께 대조하면, 단순히 두 번째 실행이 빨랐다는 관찰보다 캐시의 안전성을 잘 설명할 수 있습니다. [연재 3편 · Turborepo 캐시](https://medium.com/ekino-france/monorepo-insights-nx-turborepo-and-pnpm-3-4-751384b5a6db)
