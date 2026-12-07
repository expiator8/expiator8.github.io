---
slug: rest-change-old-clients
title: "새 API가 통과한 테스트로 옛 앱도 보호할 수 있을까?"
date: 2026-10-22
description: "구버전 클라이언트가 응답을 읽고 요청을 쓰는 경로를 분리해 호환성을 검사합니다."
categories: [Software]
tags: [개발 노트]
---

응답에 있던 `state` 문자열을 더 자세한 객체로 바꾼다고 합시다. 새 서버와 새 앱을 함께 실행하면 잘 동작합니다. 그러나 업데이트를 미룬 앱이 다음 날 예전 문자열을 읽으려는 순간 오류가 발생할 수 있습니다. 서버 배포에 걸린 시간과 실제 사용자 기기가 바뀌는 시간은 다릅니다. [버전이 다른 모바일 클라이언트의 호환성](https://medium.com/@mike.salari.dev/backward-compatible-is-five-properties-and-your-api-change-probably-checked-one-01df548faa6f) · [여러 릴리스에 걸친 REST 계약 · 미리보기](https://medium.com/spring-boot-world/designing-backward-compatible-rest-apis-across-multiple-releases-cdb932c957e3)

## 요청과 응답을 별도로 확인하기

서버가 예전 요청을 읽을 수 있는지와 예전 앱이 새 응답을 읽을 수 있는지는 다른 질문입니다. 새 필드를 추가해도 알 수 없는 필드를 거부하는 클라이언트가 있으면 실패할 수 있습니다. 타입이 그대로여도 기존 상태 값의 뜻을 바꾸면 화면은 조용히 잘못된 동작을 합니다. Go API 변경 사례의 공개 부분은 필드를 추가하고 다른 필드의 이름을 고친 뒤에 호출자별로 다른 오류가 나타난 상황을 소개합니다. [Go API의 필드 변경과 기존 클라이언트 · 미리보기](https://levelup.gitconnected.com/i-rebuilt-our-go-apis-to-stop-breaking-clients-heres-what-happened-78e15b00defa)

## 무엇을 유지하고 언제 없앨까

기존 응답을 읽는 클라이언트 표본으로 새 응답을 재생해 봅니다. 이어서 구버전이 보내는 요청을 새 서버에 넣고, 실패 시 예전 오류 코드와 재시도 조건도 유지되는지 봅니다. 옛 필드를 제거하기 전에는 아직 읽는 클라이언트가 있는지 측정할 방법과 지원 종료 기준이 있어야 합니다. 측정할 수 없는 호출자를 임의로 ‘모두 전환됨’으로 처리하면 호환 기간이 사실상 추측이 됩니다.

병행 변경과 점진적 API 배포에 관한 아래 두 주소는 본문 열람이 제한돼 관련 원문으로만 남깁니다. [병행 변경·지연 변경 패턴 · 본문 미확인](https://medium.com/@milwojarski/make-backward-incompatible-changes-backward-compatible-parallel-changes-deferred-changes-35b80881f2fa) · [API 배포의 불확실성 · 본문 미확인](https://medium.com/@yilialinn.api7/how-to-deal-with-uncertainties-in-api-deployment-2910169cef2f)
