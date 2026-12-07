---
slug: rest-change-old-clients
title: "새 API가 통과한 테스트로 옛 앱도 보호할 수 있을까?"
date: 2026-10-22
description: "구버전 클라이언트가 응답을 읽고 요청을 쓰는 경로를 분리해 호환성을 검사합니다."
categories: [Software]
tags: [개발 노트]
---

서버가 예약 상태를 더 자세히 알려 주려고 문자열 대신 객체를 반환하도록 바꿨습니다. 웹 화면은 새 응답에 맞춰 같은 날 배포했습니다. 그런데 한 달 전에 설치한 모바일 앱은 예약 목록을 열 때마다 빈 화면을 보여 줍니다. 서버 로그의 성공률이 100%라면 어디서 이 실패를 찾아야 할까요?

## 두 버전의 클라이언트로 같은 응답 읽기

먼저 옛 앱과 새 앱이 같은 응답을 각각 어떻게 읽는지 확인합니다. 예전 앱은 다음 응답에서 `state`를 문자열로 읽고, 그 값에 따라 보여 줄 화면을 고릅니다.

```json
{"id":17,"state":"ready"}
```

새 서버가 같은 이름의 값을 객체로 바꿔 `{"state":{"code":"ready","label":"준비 완료"}}`로 보낸다고 합시다. HTTP 요청은 성공하지만, 예전 앱이 응답 JSON을 앱의 데이터 타입으로 바꾸는 역직렬화(deserialization) 단계에서 실패할 수 있습니다. 대안은 기존 `state` 문자열을 그대로 두고, 새 표현을 다른 필드에 더하는 것입니다.

```json
{"id":17,"state":"ready","status":{"code":"ready","label":"준비 완료"}}
```

이 방법도 모든 클라이언트에 통하지는 않습니다. 모르는 필드를 무시하는 클라이언트는 기존 값을 계속 읽습니다. 하지만 모르는 필드가 있으면 응답을 거부하는 클라이언트는 필드를 추가하기만 해도 실패합니다. 그래서 문서에 적힌 예전 스키마와 대조하는 것만으로는 부족합니다. 실제로 배포된 앱의 디코더(응답을 해석하는 코드)에 새 응답을 넣어 보는 검사를 따로 해야 합니다. [Google AIP-180의 호환성 지침](https://google.aip.dev/180)

![oasdiff가 생성한 보고서. GET /reservations/{id}의 200 응답에서 state의 타입이 string에서 object로 바뀐 줄에 호환성 오류가 표시된다.](/img/development-notes/oasdiff-reservation-state.png)

*예시 응답을 OpenAPI 명세 두 개로 작성하고, 두 명세의 차이를 찾는 도구인 oasdiff 1.42.0으로 비교한 실제 보고서입니다. 빨간 표시는 성공 응답 안의 `state`가 문자열에서 객체로 바뀐 한 곳을 가리킵니다. 명세에서 찾은 이 필드를 담은 응답을 이전 앱에 넣어 보면, 목록 화면이 실제로 어떻게 동작하는지도 확인할 수 있습니다. [oasdiff의 호환성 판정 규칙](https://www.oasdiff.com/docs/breaking-changes) · [oasdiff의 Apache 2.0 라이선스](https://github.com/oasdiff/oasdiff/blob/v1.42.0/LICENSE)*

## 네 조합에서 읽기와 쓰기를 분리하기

앱과 서버를 각각 옛 버전과 새 버전으로 나누면 네 조합이 생깁니다. 조합마다 응답을 읽는 경로와 요청을 쓰는 경로를 따로 확인합니다.

| 조합 | 확인할 부분 |
| --- | --- |
| 옛 앱 + 옛 서버 | 보존해야 할 상태 이름과 오류 동작을 기록합니다. |
| 옛 앱 + 새 서버 | 새 응답을 읽고 기존 화면을 열며 예전 요청 형식으로 저장할 수 있어야 합니다. |
| 새 앱 + 옛 서버 | 앱을 먼저 배포하거나 서버를 되돌릴 수 있다면, 새 필드가 없는 응답도 처리해야 합니다. |
| 새 앱 + 새 서버 | 새 상태를 표시하고 수정한 값을 다시 읽었을 때 의미가 보존돼야 합니다. |

네 조합 시험에는 적어도 한 가지 **새 상태 값**을 넣어 봅니다. 기존 앱은 `ready`와 `closed`만 아는데 새 서버가 `paused`를 보낸다고 합시다. 타입은 여전히 문자열이지만, 앱이 상태별로 화면을 고르는 분기에서 실패할 수 있습니다. 모르는 값을 무조건 `ready`로 바꿔 처리하면, 일시 중지된 예약이 접수 가능한 예약처럼 잘못 보입니다. 옛 앱이 새 상태를 안전하게 표현할 방법이 없다면, 그 앱에 기능을 언제 보여 줄지나 어느 버전까지 지원할지를 따로 정합니다.

옛 앱의 디코더가 새 필드를 거부한다면 두 응답 형식(계약)을 서로 다른 경로에 둘 수 있습니다. Miłosz Wojarski가 [병행 변경과 지연 변경 패턴을 설명한 글](https://medium.com/@milwojarski/make-backward-incompatible-changes-backward-compatible-parallel-changes-deferred-changes-35b80881f2fa)에서 필터 요청을 바꿀 때 쓴 방법입니다. 예약 목록이라면 `/v1/reservations`는 기존 문자열을, `/v2/reservations`는 새 객체를 반환합니다. 먼저 두 경로를 모두 배포하고, 이미 설치된 앱으로 첫 경로가 그대로 동작하는지 확인합니다. 그다음 새 앱이 두 번째 경로를 쓰게 합니다. 그러면 앱 배포가 늦어져도 옛 경로로 계속 운영할 수 있습니다. 반대로 두 번째 경로가 생기기 전에 새 앱이 나가면 새 앱은 첫 접속부터 404를 받습니다.

서버에 두 경로가 모두 있어도, API 게이트웨이 설정을 되돌리면 결과가 또 달라집니다. YiliaLin이 [API 배포의 불확실성을 다룬 글](https://medium.com/@yilialinn.api7/how-to-deal-with-uncertainties-in-api-deployment-2910169cef2f)에서 소개한 방식은 API7 Enterprise 3.9 계열에서도 쓰였습니다. 이 방식에서 배포 단위는 게이트웨이 그룹에 게시한 서비스 설정의 버전입니다. 그래서 `/v2` 경로를 추가한 설정 버전만 되돌리면, 새 서버가 정상 동작하는데도 새 앱의 요청이 서버까지 가지 못할 수 있습니다. 앱의 디코더는 저장해 둔 응답으로 확인하고, 경로는 실제 게이트웨이를 거쳐 두 버전의 요청을 보내 확인합니다. 두 결과가 모두 있어야 어느 계층부터 되돌려도 되는지 판단할 수 있습니다. API7 Gateway 3.10부터는 서비스 구성을 게이트웨이 그룹에서 직접 관리하며, 이 게시·버전 롤백 단계가 없어졌습니다. [API7 3.10 변경 기록](https://docs.api7.ai/api7-gateway/3.9.x/release-notes/3.10.0) · [API7의 배포 환경 및 구성 버전 관리 설명](https://api7.ai/blog/api7-for-successful-api-deployment)

## 호환 필드를 제거할 근거

호환용 필드를 언제 지워도 되는지는 요청 통계만으로 판단할 수 없습니다. 서버는 어떤 앱 버전이 요청하는지는 집계할 수 있지만, 그 앱이 응답의 어느 필드를 읽었는지까지 자동으로 알 수는 없습니다. 오래 오프라인이던 기기가 다시 접속할 수도 있습니다. 그래서 최소 지원 버전, 파트너가 새 형식으로 전환했다는 확인, 오류 응답과 재시도 조건까지 포함한 계약 시험(contract test)을 함께 근거로 씁니다. 폐기 일정을 먼저 알리고 필요한 기간 동안 두 표현을 유지합니다. 그래야 사용량이 줄어든 날을 호환을 끝내도 되는 날로 착각하지 않습니다. [Azure의 웹 API 설계와 버전 관리](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)

정리하면, 새 서버가 통과한 테스트는 새 앱과 새 서버의 조합만 보호합니다. 옛 앱을 보호하려면 배포된 앱의 디코더와 실제 경로로 옛 조합을 따로 시험해야 합니다.

## 함께 읽은 글

- **구버전 클라이언트와 여러 릴리스**  [버전이 다른 모바일 클라이언트의 호환성](https://medium.com/@mike.salari.dev/backward-compatible-is-five-properties-and-your-api-change-probably-checked-one-01df548faa6f) · [여러 릴리스에 걸친 REST 계약 · 미리보기](https://medium.com/spring-boot-world/designing-backward-compatible-rest-apis-across-multiple-releases-cdb932c957e3) · [Go API의 필드 변경과 기존 클라이언트 · 미리보기](https://levelup.gitconnected.com/i-rebuilt-our-go-apis-to-stop-breaking-clients-heres-what-happened-78e15b00defa)
- **병행 변경과 게이트웨이 배포**  [병행 변경·지연 변경 패턴 · 전문 확인](https://medium.com/@milwojarski/make-backward-incompatible-changes-backward-compatible-parallel-changes-deferred-changes-35b80881f2fa) · [API 배포의 불확실성 · 전문 확인](https://medium.com/@yilialinn.api7/how-to-deal-with-uncertainties-in-api-deployment-2910169cef2f)
