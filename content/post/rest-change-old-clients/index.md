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

예전 앱은 다음 응답에서 `state`를 문자열로 읽고 화면을 고릅니다.

```json
{"id":17,"state":"ready"}
```

새 서버가 같은 이름의 값을 객체로 바꿔 `{"state":{"code":"ready","label":"준비 완료"}}`로 보내면 HTTP 요청은 성공해도 예전 앱의 역직렬화가 실패할 수 있습니다. 새 표현을 다른 필드에 더하고 기존 문자열을 유지하면 다음과 같이 시험할 수 있습니다.

```json
{"id":17,"state":"ready","status":{"code":"ready","label":"준비 완료"}}
```

이 방법도 모든 클라이언트에 통하지는 않습니다. 새 필드를 무시하는 클라이언트라면 기존 값을 계속 읽지만, 알려지지 않은 필드를 거부하는 클라이언트라면 추가만 해도 실패합니다. 문서상의 예전 스키마를 읽는 것과 실제 배포된 클라이언트의 디코더로 응답을 재생하는 일은 다른 검사입니다. [Google AIP-180의 호환성 지침](https://google.aip.dev/180)

## 네 조합에서 읽기와 쓰기를 분리하기

| 조합 | 확인할 부분 |
| --- | --- |
| 옛 앱 + 옛 서버 | 보존해야 할 상태 이름과 오류 동작을 기록합니다. |
| 옛 앱 + 새 서버 | 새 응답을 읽고 기존 화면을 열며 예전 요청 형식으로 저장할 수 있어야 합니다. |
| 새 앱 + 옛 서버 | 앱을 먼저 배포하거나 서버를 되돌릴 수 있다면, 새 필드가 없는 응답도 처리해야 합니다. |
| 새 앱 + 새 서버 | 새 상태를 표시하고 수정한 값을 다시 읽었을 때 의미가 보존돼야 합니다. |

여기에 적어도 한 가지 **새 상태 값**을 넣어 봅니다. 예를 들어 기존 앱이 `ready`와 `closed`만 아는데 새 서버가 `paused`를 내려주면 타입은 여전히 문자열이지만 화면 분기에서 실패할 수 있습니다. 무조건 `ready`로 치환하면 일시 중지한 예약을 접수 가능으로 잘못 보일 수도 있습니다. 구버전이 안전하게 표현할 수 있는 의미가 없으면 해당 클라이언트에 기능을 노출하는 시점이나 지원 범위를 따로 정합니다.

테스트를 통과한 서버 옆에서 게이트웨이의 경로 규칙이나 접근 설정이 달라질 수도 있습니다. API7의 공개 설명처럼 시험 환경에서 확인한 설정을 버전으로 식별하면 어느 경로·권한 규칙을 운영으로 옮겼는지 추적할 수 있습니다. 이 확인은 구버전 앱이 응답을 읽는 검사와 별개입니다. [API7의 배포 환경 및 구성 버전 관리 설명](https://api7.ai/blog/api7-for-successful-api-deployment)

## 호환 필드를 제거할 근거

서버에서 어떤 앱 버전이 요청하는지 집계할 수 있어도 응답의 어느 필드를 읽었는지까지 자동으로 알 수는 없습니다. 오래 오프라인이었던 기기가 돌아올 수도 있습니다. 최소 지원 버전, 파트너의 전환 확인, 오류 응답과 재시도 조건을 포함한 계약 시험을 함께 사용합니다. 폐기 일정을 먼저 알리고 필요한 기간 동안 두 표현을 유지해야, 사용량이 줄어든 날과 실제로 호환을 종료할 수 있는 날을 혼동하지 않습니다. [Azure의 웹 API 설계와 버전 관리](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)

## 함께 읽은 글

- **구버전 클라이언트와 여러 릴리스**  [버전이 다른 모바일 클라이언트의 호환성](https://medium.com/@mike.salari.dev/backward-compatible-is-five-properties-and-your-api-change-probably-checked-one-01df548faa6f) · [여러 릴리스에 걸친 REST 계약 · 미리보기](https://medium.com/spring-boot-world/designing-backward-compatible-rest-apis-across-multiple-releases-cdb932c957e3) · [Go API의 필드 변경과 기존 클라이언트 · 미리보기](https://levelup.gitconnected.com/i-rebuilt-our-go-apis-to-stop-breaking-clients-heres-what-happened-78e15b00defa)
- **병행 변경 및 배포에 관한 원문 주소**  [병행 변경·지연 변경 패턴 · 본문 미확인](https://medium.com/@milwojarski/make-backward-incompatible-changes-backward-compatible-parallel-changes-deferred-changes-35b80881f2fa) · [API 배포의 불확실성 · 본문 미확인](https://medium.com/@yilialinn.api7/how-to-deal-with-uncertainties-in-api-deployment-2910169cef2f)
