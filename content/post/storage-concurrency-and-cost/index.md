---
slug: storage-concurrency-and-cost
title: "마지막 좌석을 두 사람이 동시에 예약하면"
date: 2026-09-07
description: "잠금, 연결 풀, 데이터 구조와 조회 비용을 서로 다른 문제로 나눠 판단합니다."
categories: [Software]
tags: [개발 노트]
---

좌석이 하나 남았다는 응답을 두 고객이 동시에 받았습니다. 화면을 자주 갱신해도 두 사람이 동시에 예약을 확정할 수 있는 문제는 해결되지 않습니다. 티켓 판매 예제에서 쟁점은 목록이 얼마나 빨리 보이느냐와, 마지막 좌석의 소유자를 어디서 확정하느냐로 나뉩니다. [티켓 판매의 경합과 잠금 · 미리보기](https://codefarm0.medium.com/building-a-ticketing-system-concurrency-locks-and-race-conditions-182e0932d962)

## 데이터가 바뀌는 바로 그 순간

잔여 수가 양수인 경우에만 하나 줄이는 조건부 갱신이라면, 갱신한 행 수가 0인 요청에는 이미 소진됐다는 결과를 줄 수 있습니다. 이미 읽은 문서를 수정하는 화면은 읽을 때 본 버전이 여전히 최신인지 저장 시점에 검사할 수도 있습니다. 같은 레코드에 업데이트가 몰리는 빈도와 실패한 요청을 다시 처리할 수 있는지가 판단 기준입니다. 두 담당자가 같은 항목을 고치는 상황을 제시한 글이 이 차이를 보여 줍니다. [낙관적 잠금과 원자적 갱신 · 미리보기](https://blog.stackademic.com/junior-devs-rely-on-pessimistic-locks-senior-devs-prefer-optimistic-or-atomic-sql-heres-exactly-6177e3569355)

연결 풀은 DB에 들어갈 동시 연결 수를 제어합니다. 풀을 키운다고 좌석이 늘거나 같은 행을 두 번 갱신할 수 있는 것은 아닙니다. 여러 프로세스의 풀을 합한 최대치와 실제 쿼리 대기를 함께 봅니다. 저장된 풀 설정 원문은 본문을 확인하지 못해 특정 권장값과 효과 수치는 인용하지 않습니다. [DB 연결 풀 설정에 관한 원문 · 본문 미확인](https://rizqimulki.com/%EF%B8%8F-the-connection-pool-setting-that-prevents-99-of-database-crashes-according-to-real-data-c12e796f7f73)

## 어떤 질문에 답할 자료를 저장할 것인가

이미 팔린 좌석인지 확인하는 조회, 앞에서부터 몇 개를 가져오는 조회, 판매량 순으로 공연을 나열하는 조회는 접근 방식이 다릅니다. 자료구조 입문 글처럼 먼저 어떤 연산을 자주 할지 적어 보면, 반복 조회를 위해 중복 데이터를 유지할 만큼 읽기 비용이 큰지 판단하기 쉽습니다. JOIN의 비용을 다룬 사례도 실행 계획, 반환 행 수, 갱신 시 추가 비용까지 재현해야 다른 데이터에 적용할 수 있습니다. [문제에 맞는 자료구조 선택 · 미리보기](https://medium.com/@noahblogwriter2025/the-12-data-structures-every-developer-should-master-before-an-interview-a5be06a5c71d) · [여러 테이블을 결합하는 조회의 비용 · 미리보기](https://medium.com/@Krishnajlathi/forget-sql-joins-these-4-patterns-made-my-queries-10x-faster-c1b052598ba0)

엔진 선택에서도 측정 조건을 유지해야 합니다. 같은 읽기·쓰기 비율과 일관성 요구, 인덱스, 백업·복구 조건으로 가격과 지연을 비교합니다. PostgreSQL 18의 변경을 다룬 글은 버전을 바꾼 뒤에도 같은 조건에서 다시 측정해야 한다는 질문을 더해 줍니다. [PostgreSQL 18의 성능 변화 · 미리보기](https://medium.com/@maahisoft20/postgres-18-arrives-7-features-that-will-change-your-stack-bc35f79fbe78)

다음 두 주소는 같은 저자가 문서형 DB와 관계형 DB의 용도 및 운영 비용을 비교한 글입니다. 본문을 확인하지 못해 금액이나 어느 제품이 유리하다는 결론을 근거로 쓰지 않았습니다. [MongoDB와 PostgreSQL의 사용 사례 · 본문 미확인](https://medium.com/@ArkProtocol1/mongodbs-only-use-case-is-developers-who-don-t-understand-postgresql-d9d1130dbf80) · [MongoDB와 PostgreSQL의 운영비 비교 · 본문 미확인](https://medium.com/@ArkProtocol1/mongodb-charged-us-94k-month-postgresql-does-it-for-free-f1a521dff245)
