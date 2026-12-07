---
slug: storage-concurrency-and-cost
title: "마지막 좌석을 두 사람이 동시에 예약하면"
date: 2026-09-07
description: "잠금, 연결 풀, 데이터 구조와 조회 비용을 서로 다른 문제로 나눠 판단합니다."
categories: [Software]
tags: [개발 노트]
---

공연장의 마지막 한 좌석을 두 고객이 거의 동시에 잡습니다. 고객 A와 B 모두 좌석 조회에서 ‘1석 남음’을 봤습니다. 이제 어떤 응답을 줘야 정확할까요? 두 사람 모두 같은 값을 읽은 것 자체는 오류가 아닙니다. 두 사람에게 모두 판매가 확정되는 순간 문제가 됩니다.

## 읽은 뒤 쓰면 왜 두 사람이 성공하는가

| 순서 | 고객 A | 고객 B |
| --- | --- | --- |
| 1 | 남은 좌석 1을 읽음 | |
| 2 | | 남은 좌석 1을 읽음 |
| 3 | 읽은 수에서 1을 빼고 0을 저장 | |
| 4 | | 이미 읽어 둔 수에서 1을 빼고 0을 저장 |

마지막 숫자는 정확해 보입니다. 하지만 애플리케이션이 두 갱신을 모두 ‘예약 성공’으로 돌려줬다면 확정된 예약은 두 건입니다. 테스트의 기대값에는 남은 수뿐 아니라 누구에게 성공 응답이 갔는지, 예약 행이 몇 개 생겼는지도 들어가야 합니다.

## 좌석을 줄이는 문장에 판매 조건 넣기

PostgreSQL의 기본 `READ COMMITTED` 격리 수준에서 공연별 재고 행 하나를 갱신한다고 가정합니다. 다음 문장은 재고가 양수일 때만 해당 행의 값을 줄입니다.

```sql
UPDATE performance_inventory
SET remaining = remaining - 1
WHERE performance_id = 17 AND remaining > 0
RETURNING remaining;
```

첫 트랜잭션이 행을 갱신하고 아직 커밋하지 않았다면 두 번째 갱신은 기다립니다. 첫 트랜잭션이 커밋한 뒤에는 바뀐 행에서 조건을 다시 평가합니다. 남은 수가 0이면 두 번째 문장은 행을 반환하지 않습니다. 첫 번째 갱신이 롤백됐다면 두 번째 문장이 성공할 수 있습니다. 성공한 요청은 **같은 트랜잭션 안에서** 예약 행을 만들고, 커밋이 완료된 뒤 고객에게 확정을 알립니다. 그래야 예약 저장 실패 시 재고 차감도 취소됩니다. [PostgreSQL 격리 수준과 조건 재평가](https://www.postgresql.org/docs/current/transaction-iso.html) · [UPDATE와 RETURNING](https://www.postgresql.org/docs/current/sql-update.html)

반환 행이 없다는 결과만으로 매진과 존재하지 않는 공연을 구별할 수는 없습니다. API에서 둘을 구분해야 하는지 정하고 그 계약에 맞게 조회합니다. 또 네트워크가 끊겨 같은 고객이 다시 신청하는 경우는 별개의 문제입니다. 남은 좌석이 두 개라면 동일한 요청이 두 번 성공할 수 있어, 한 번의 구매 의도를 구분하고 기존 결과를 찾을 방법이 필요합니다.

## 목록 조회가 느린 문제는 별도로 측정하기

좌석 목록을 빠르게 만들려고 캐시를 두어도 판매 확정에는 저장소의 현재 조건이 필요합니다. 반대로 목록을 매번 잠그면 읽는 사람까지 판매 대기열에 들어갑니다. 목록의 응답 지연, 판매 갱신의 잠금 대기, 연결 풀을 기다리는 시간을 나눠 측정합니다. 하나의 재고 행에 요청이 몰릴 때 연결 수만 늘리면 줄을 DB 앞으로 옮기는 데 그칠 수 있습니다.

여러 엔진이나 JOIN 방식을 비교한다면 먼저 어떤 연산을 얼마나 자주 실행하는지, 보존할 일관성과 실패 복구 조건이 같은지 적어 봅니다. 개별 문서가 독립적으로 바뀌는 데이터와 같은 좌석을 두 사람이 동시에 살 수 없는 데이터는 같은 크기라도 시험해야 할 부하가 다릅니다.

## 함께 읽은 글

- **동시 쓰기와 연결 수**  [티켓 판매의 경합과 잠금 · 미리보기](https://codefarm0.medium.com/building-a-ticketing-system-concurrency-locks-and-race-conditions-182e0932d962) · [낙관적 잠금과 원자적 갱신 · 미리보기](https://blog.stackademic.com/junior-devs-rely-on-pessimistic-locks-senior-devs-prefer-optimistic-or-atomic-sql-heres-exactly-6177e3569355) · [DB 연결 풀 설정에 관한 원문 · 본문 미확인](https://rizqimulki.com/%EF%B8%8F-the-connection-pool-setting-that-prevents-99-of-database-crashes-according-to-real-data-c12e796f7f73)
- **자료구조와 조회 비용**  [문제에 맞는 자료구조 선택 · 미리보기](https://medium.com/@noahblogwriter2025/the-12-data-structures-every-developer-should-master-before-an-interview-a5be06a5c71d) · [여러 테이블을 결합하는 조회의 비용 · 미리보기](https://medium.com/@Krishnajlathi/forget-sql-joins-these-4-patterns-made-my-queries-10x-faster-c1b052598ba0) · [PostgreSQL 18의 성능 변화 · 미리보기](https://medium.com/@maahisoft20/postgres-18-arrives-7-features-that-will-change-your-stack-bc35f79fbe78)
- **엔진 선택에 관한 원문 주소**  [MongoDB와 PostgreSQL의 사용 사례 · 본문 미확인](https://medium.com/@ArkProtocol1/mongodbs-only-use-case-is-developers-who-don-t-understand-postgresql-d9d1130dbf80) · [MongoDB와 PostgreSQL의 운영비 비교 · 본문 미확인](https://medium.com/@ArkProtocol1/mongodb-charged-us-94k-month-postgresql-does-it-for-free-f1a521dff245)
