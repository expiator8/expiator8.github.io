---
slug: monorepo-task-inputs
title: "패키지 하나를 고쳤을 때 모노레포는 무엇을 다시 빌드할까?"
date: 2026-02-11
description: "의존성 그래프와 작업 그래프를 나누고, 같은 변경으로 pnpm·Nx·Turborepo의 역할을 비교합니다."
categories: [Software]
tags: [개발 노트]
---

달력 앱의 표시 언어를 영어에서 한국어로 바꿨는데, CI에서 만든 화면에는 여전히 `January`가 보입니다. 빌드 로그는 성공입니다. 로컬에서 캐시를 비우고 빌드하면 `1월`이 나옵니다. 이 경우에는 캐시 적중(cache hit), 즉 빌드 도구가 입력이 같다고 보고 이전 결과를 재사용한 것이 오히려 고장 신호입니다. 결과를 바꿔야 할 입력이 캐시 키에서 빠졌기 때문입니다.

## 패키지와 작업을 따로 그려 보기

무엇을 다시 빌드할지 판단하려면 패키지 사이의 의존 관계와 각 빌드 작업이 실제로 읽는 입력을 따로 봐야 합니다. 예시 저장소에는 달력(`calendar`), 날짜 포맷터(`date-format`), 문서 사이트(`docs`) 세 패키지가 있습니다. 달력은 포맷터 패키지가 빌드한 파일을 읽고, 문서 사이트는 두 패키지를 전혀 사용하지 않는다고 가정합니다.

| 작업 | 실제로 읽는 것 | 남기는 것 |
| --- | --- | --- |
| 포맷터 빌드 | 포맷터 소스와 컴파일 설정 | 배포할 JS 파일 |
| 달력 빌드 | 달력 소스, 빌드된 포맷터, 빌드 시점의 언어 설정 | 브라우저에 보낼 번들 |
| 문서 빌드 | 문서 원고와 설정 | 정적 HTML |

pnpm workspace는 달력이 저장소 안의 포맷터 패키지를 참조할 수 있게 해 줍니다. 하지만 달력이 포맷터의 빌드된 파일을 읽는다는 사실까지 반영하려면, 포맷터 빌드를 달력 빌드의 선행 작업으로 따로 두어야 합니다. 반대로 문서 빌드는 달력 빌드가 끝나기를 기다릴 이유가 없습니다. 이처럼 패키지 간 의존 관계를 작업 순서로 옮길 때는 각 작업이 실제로 읽는 파일부터 확인합니다.

![Turborepo 공식 작업 그래프. 위쪽 apps/web의 build가 아래 packages/ui와 packages/utils의 build에 각각 연결돼 있다.](/img/development-notes/turborepo-task-graph.webp)

*Héla Ben Khalfallah가 Nx·pnpm·Turborepo를 비교한 [모노레포 연재](https://medium.com/ekino-france/monorepo-insights-nx-pnpm-and-turborepo-1-4-cf7e792a87da)가 참고한 Turborepo 공식 문서의 그림입니다. 선의 양 끝은 각 패키지 안의 `build` 작업입니다. `apps/web` 빌드는 두 라이브러리 빌드를 모두 기다립니다. 반면 아래 두 빌드 사이에는 선이 없으므로 어느 쪽도 상대보다 먼저 끝날 필요가 없습니다. [Turborepo 원본 도표](https://turborepo.dev/docs/core-concepts/package-and-task-graph#task-graph) · [MIT 고지](/img/development-notes/turborepo-MIT.txt)*

## 캐시가 틀린 경우를 재현하기

이 예에서 캐시가 틀린 결과를 낸 것은 달력 빌드가 읽는 언어 설정이 캐시 키에 없었기 때문입니다. 달력은 `CALENDAR_LOCALE` 환경변수를 읽어 월 이름을 번들에 넣습니다. Turborepo에서는 세 가지를 따로 선언합니다. 이 환경변수를 작업 해시(캐시 키)에 넣으려면 달력 빌드 작업의 `env`에, 생성된 번들 디렉터리는 `outputs`에, 먼저 실행할 빌드는 `dependsOn`에 적습니다. 캐시에 기록할 입력, 복원할 파일, 먼저 실행할 작업은 서로 다른 설정입니다. [Turborepo 작업 설정](https://turborepo.dev/docs/crafting-your-repository/configuring-tasks) · [환경변수와 작업 해시](https://turborepo.dev/docs/crafting-your-repository/using-environment-variables)

![포맷터의 캐시된 산출물과 바뀐 표시 언어가 달력 빌드의 입력이 되는 그림](/img/development-notes/task-cache-inputs.webp)

*언어 변경이 달력의 빌드 입력에 들어 있어야 포맷터 산출물은 재사용하면서 달력 산출물만 다시 만들 수 있습니다.*

설정이 맞는지는 세 번 빌드해 확인합니다. 먼저 같은 커밋에서 영어로 한 번 빌드해 화면에 `January`가 표시되는지 확인합니다. 다음 실행에서는 언어만 한국어로 바꿉니다. 아직 한국어 결과를 만든 적이 없다면 달력 빌드는 다시 실행돼야 합니다. 포맷터는 언어를 입력으로 받지 않으므로, 이 예에서 포맷터 결과는 재사용할 수 있습니다. 마지막으로 한국어 설정을 유지한 채 달력 출력 디렉터리만 비우고 다시 실행합니다. 캐시가 적중한 뒤에도 번들이 복원되고 같은 ‘1월’이 보이면, 입력 판정과 출력 복원을 모두 확인한 셈입니다.

## 실행 시간을 비교할 때 남길 기록

Nx와 Turborepo의 빌드 시간을 비교한다면 세 경우를 따로 기록합니다. **처음 빌드**, **입력이 같은 두 번째 빌드**, **공용 패키지 하나를 바꾼 빌드**입니다. 원격 캐시(여러 컴퓨터가 함께 쓰는 빌드 결과 저장소)가 이미 채워진 도구와 비어 있는 도구를 비교하면, 도구 자체의 차이와 이전 실행의 효과가 섞입니다.

앱이 설정값을 빌드할 때가 아니라 실행할 때만 읽는다면, 그 값은 빌드 결과를 바꾸지 않습니다. 이런 앱에서는 처음의 언어 변경 실험을 빌드 캐시가 아니라 배포 설정 검사로 옮겨야 합니다. 결국 캐시 키에는 빌드 결과를 실제로 바꾸는 값이 들어가야 합니다. 하나라도 빠지면 이 글의 달력처럼 캐시 적중이 틀린 결과를 돌려줍니다.

## 함께 읽은 글

- **그래프와 캐시**  [연재 1편 · 의존성과 작업 그래프](https://medium.com/ekino-france/monorepo-insights-nx-pnpm-and-turborepo-1-4-cf7e792a87da) · [연재 2편 · Nx와 분산 실행](https://medium.com/ekino-france/monorepo-insights-nx-pnpm-and-turborepo-2-4-e6d5837570ad) · [연재 3편 · Turborepo 캐시](https://medium.com/ekino-france/monorepo-insights-nx-turborepo-and-pnpm-3-4-751384b5a6db)
- **워크스페이스의 역할**  [연재 4편 · pnpm workspace 조합](https://medium.com/ekino-france/monorepo-insights-nx-turborepo-and-pnpm-4-4-96a3fb363cf4)
