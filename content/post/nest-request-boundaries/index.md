---
slug: nest-request-boundaries
title: "NestJS 요청 한 건에서 인증·업무 처리·이벤트를 어디에 둘까?"
date: 2026-02-23
description: "요청을 받는 지점, 권한 판단, 외부 연동과 비동기 후속 작업의 경계를 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

회의실 예약 API에서 “예약할 수 없습니다”라는 결과가 돌아왔습니다. 로그인한 사람이 다른 조직의 방을 골랐을 수도 있고, 자기 조직의 방이 이미 예약으로 찼을 수도 있습니다. 두 경우를 나누지 않으면 운영자는 권한을 넓혀야 할지 예약 규칙을 고쳐야 할지 알 수 없습니다. 이 글은 NestJS 요청 한 건이 거치는 단계마다 무엇을 판단해야 하는지 나눠 봅니다.

## 한 요청을 역할별로 읽기

요청 한 건을 단계별로 나눠 보면 각 단계가 무엇을 판단해야 하는지 분명해집니다. 예시 요청은 `POST /rooms/17/reservations`입니다. 인증 계층에서 확인한 사용자 민지는 ‘북쪽 연구실’ 소속이고, 요청 본문에는 예약 시작·종료 시각만 들어 있습니다. 사용자의 인증 정보와 방을 소유한 조직은 클라이언트가 보낸 값이 아니라 서버가 확인한 값이어야 합니다.

NestJS는 요청을 미들웨어, 가드(guard), 파이프(pipe), 인터셉터(interceptor) 같은 단계로 나눠 처리합니다. 이 요청에서 각 단계가 맡을 일은 다음과 같습니다.

| 어느 단계인가 | 이 요청에서 확인하거나 바꿀 것 |
| --- | --- |
| 미들웨어 | 요청의 추적 ID와 시작 시각을 남깁니다. |
| 인증·권한 가드 | 인증된 사용자가 예약 기능을 쓸 수 있는지 판단합니다. |
| 입력 파이프 | 본문 시각의 형식처럼 요청 계약만으로 확인할 수 있는 조건을 검사합니다. |
| 예약 처리 | 사용자의 조직이 접근할 수 있는 방을 찾고, 시간 중복을 확인한 뒤 예약을 확정합니다. |
| 응답을 감싼 인터셉터 | 처리 시간을 기록하거나 성공 결과를 정해진 응답 모양으로 바꿉니다. |

이때 실행 순서를 알아야 합니다. NestJS에서는 가드가 인터셉터와 파이프보다 먼저 실행됩니다. 그러므로 가드가 거절한 요청은 컨트롤러에 붙인 인터셉터까지 오지 않습니다. 인터셉터 안에서 모든 요청을 기록하겠다는 설계로는 거절된 요청을 남길 수 없다는 뜻입니다. 그래서 시작 시각은 가드보다 앞단에서 기록하고, 거절된 요청도 필요한 수준으로 남는지 확인합니다. [NestJS 요청 수명주기](https://docs.nestjs.com/faq/request-lifecycle) · [가드의 실행 문맥](https://docs.nestjs.com/guards)

## 어느 계층의 판단이 틀렸는지 확인하는 입력

권한 판단과 예약 규칙 중 어느 쪽이 틀렸는지는, 같은 시각에 사용자만 바꾼 세 요청으로 가려낼 수 있습니다. 첫 번째는 그 방을 쓸 수 있는 조직의 사용자, 두 번째는 같은 조직에서 같은 시간을 예약하려는 다른 사용자, 세 번째는 다른 조직의 사용자입니다. 첫 요청은 예약을 만들어야 합니다. 두 번째 요청은 권한 검사를 통과하더라도 시간 중복으로 거절돼야 합니다. 세 번째 요청은 그 방의 예약 내역까지 볼 수 없어야 합니다. 방의 존재 자체를 숨기는 계약이라면, 다른 조직의 방과 없는 방에 대한 응답 형태도 같게 맞춥니다.

두 요청이 모두 ‘아직 비어 있다’고 읽은 뒤 각자 저장할 수 있는 구현이라면, 가드가 정확해도 중복 예약이 생깁니다. DB에 저장하는 순간까지 시간 중복 규칙을 지키는 책임은 예약 처리 단계에 있습니다. 가드가 읽은 캐시나 애플리케이션이 받은 요청 순서만으로는 이 규칙을 보장할 수 없습니다. 이런 경합(race condition)은 요청을 차례로 보내는 검사로는 재현되지 않습니다. 동시 요청 검사에서 무엇을 대조할지는 [Spring 대출 API의 동시 요청 검사](/p/spring-error-boundary/#테스트가-지나치기-쉬운-실패)에 정리했습니다.

## 확정 이후의 일

예약을 확정한 뒤에 이어지는 알림은 예약 자체와 실패하는 방식이 다릅니다. 예약이 확정되면 달력 서비스와 안내 메일이 반응한다고 합시다. 메일이 실패했다고 예약까지 실패로 응답하면 안 되는 이유, 그리고 저장과 발행 사이에 프로세스가 종료돼도 알림을 잃지 않는 방법(아웃박스 패턴)은 [대출은 됐는데 영수증 메일만 실패한 경우](/p/spring-error-boundary/#대출은-됐는데-영수증-메일만-실패했다면)에서 다뤘습니다.

요청 안에서 다른 서비스를 바로 호출할지, 저장해 둔 사건을 나중에 전달할지는 **이 요청에서 지금 확정해야 할 결과**로 결정합니다. 이렇게 처리 경로가 나뉘면 추적 ID(trace ID)로 각 경로의 진행 상황을 이어 보고, 예약 식별자로 어느 예약의 후속 작업인지 구분합니다.

![Jaeger에서 주문 요청 하나를 펼친 화면. order-service의 outbox-write 아래로 kafka-connect와 shipment-service의 작업이 시간순으로 이어진다.](/img/development-notes/debezium-jaeger.webp)

*Debezium의 Quarkus 주문 예제를 분산 추적 도구인 Jaeger로 추적한 실제 화면입니다. 위쪽 `order-service`의 요청 구간이 끝난 뒤에도, 오른쪽에는 배송을 처리하는 `shipment-service`의 막대가 이어집니다. 예약 API에서도 응답 시간과 후속 알림의 완료 시간을 이렇게 나눠 보면 어느 쪽이 늦었는지 알 수 있습니다. [Debezium 예제의 추적 화면](https://github.com/debezium/debezium-examples/blob/c0588b594e9b28d3300073e881a6717be18b7e2f/outbox/jaeger.png) · [Apache 2.0](/img/development-notes/debezium-Apache-2.0.txt)*

정리하면, 요청 한 건 안에서 권한은 가드가, 시간 중복 규칙은 저장하는 순간까지 예약 처리가, 확정 이후의 알림은 별도의 후속 경로가 맡습니다. 실패 응답과 기록도 이 단계에 맞춰 나눠야, 운영자가 권한을 고칠지 예약 규칙을 고칠지 판단할 수 있습니다.

## 함께 읽은 글

- **수명주기와 접근 판단**  [미들웨어·가드·인터셉터의 차이](https://medium.com/@parasbhatiwal/middleware-guards-and-interceptors-in-nestjs-do-we-really-need-all-three-f06e981cb9cc) · [가드의 판단 순서와 비용](https://medium.com/@connect.hashblock/10-nestjs-guard-patterns-that-boost-performance-07982ec0739d) · [라우트와 입력에 붙이는 데코레이터 · 미리보기](https://medium.com/@priyansu011/10-nestjs-decorators-youll-use-every-day-and-why-they-re-awesome-663b1536a7e8)
- **제공자와 공통 설정**  [의존성 주입과 운영 환경](https://medium.com/@bhagyarana80/nestjs-architecture-that-survived-real-production-traffic-d690fc6afefd) · [Redis 클라이언트 통합](https://medium.com/javascript-in-plain-english/the-missing-redis-toolkit-for-nestjs-5e80b5d1d775) · [설정과 요청 제한 모듈](https://medium.com/@Modexa/7-nestjs-modules-that-make-your-backend-feel-faster-2ce3c46b6a24)
- **데이터 격리와 초기화**  [테넌트 문맥과 스키마 선택](https://medium.com/@anurag.ydv36/the-multi-tenant-system-design-question-that-changed-how-i-build-backends-forever-312ebd6399ca) · [TypeORM 마이그레이션과 초기 데이터 · 미리보기](https://ismatbabir.medium.com/unlocking-database-mastery-how-typeorm-migrations-and-seeders-transformed-my-nestjs-workflow-6d2ebcab4250)
- **프로세스 밖의 전달**  [gRPC의 오류와 요청 추적](https://medium.com/@Nexumo_/nestjs-grpc-in-2026-without-a-framework-war-833a46f98905) · [요청과 이벤트가 만드는 의존 관계](https://blog.attara.dev/event-driven-everything-how-to-think-and-build-in-events-instead-of-requests-617f63ca6164)
