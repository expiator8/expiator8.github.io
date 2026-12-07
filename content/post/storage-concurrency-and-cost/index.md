---
slug: storage-concurrency-and-cost
title: "마지막 좌석을 두 사람이 동시에 예약하면"
date: 2026-09-07
description: "잠금, 연결 풀, 데이터 구조와 조회 비용을 서로 다른 문제로 나눠 판단합니다."
categories: [Software]
tags: [개발 노트]
---

공연장의 마지막 한 좌석을 두 고객이 거의 동시에 잡습니다. 고객 A와 B 모두 좌석 조회 화면에서 ‘1석 남음’을 봤습니다. 이제 어떤 응답을 줘야 정확할까요? 두 사람이 같은 값을 읽은 것 자체는 오류가 아닙니다. 문제는 두 사람 모두에게 판매가 확정될 때 생깁니다.

## 읽은 뒤 쓰면 왜 두 사람이 성공하는가

남은 수를 읽고 애플리케이션에서 1을 뺀 뒤 저장하면 두 요청이 모두 성공할 수 있습니다.

| 순서 | 고객 A | 고객 B |
| --- | --- | --- |
| 1 | 남은 좌석 1을 읽음 | |
| 2 | | 남은 좌석 1을 읽음 |
| 3 | 읽은 수에서 1을 빼고 0을 저장 | |
| 4 | | 이미 읽어 둔 수에서 1을 빼고 0을 저장 |

마지막에 저장된 0은 정확해 보입니다. 하지만 애플리케이션이 두 갱신에 모두 ‘예약 성공’을 돌려줬다면, 좌석은 하나인데 확정된 예약은 두 건입니다. 그래서 테스트의 기대값에는 남은 수뿐 아니라 누구에게 성공 응답이 갔는지, 예약 행이 몇 개 생겼는지도 들어가야 합니다.

## 좌석을 줄이는 문장에 판매 조건 넣기

해결책은 ‘남은 좌석이 있을 때만 줄인다’는 판매 조건을 UPDATE 문 자체에 넣는 것입니다. PostgreSQL의 기본 격리 수준인 `READ COMMITTED`에서 공연별 재고 행 하나를 갱신한다고 가정합니다. 다음 문장은 재고가 양수일 때만 해당 행의 값을 줄이고, 줄인 뒤의 값을 돌려줍니다.

```sql
UPDATE performance_inventory
SET remaining = remaining - 1
WHERE performance_id = 17 AND remaining > 0
RETURNING remaining;
```

첫 트랜잭션이 행을 갱신하고 아직 커밋하지 않았다면 두 번째 갱신은 기다립니다. 첫 트랜잭션이 커밋하면, 두 번째 문장은 바뀐 행을 기준으로 조건을 다시 평가합니다. 남은 수가 0이 됐으므로 두 번째 문장은 행을 반환하지 않습니다. 첫 번째 갱신이 롤백됐다면 두 번째 문장이 성공할 수 있습니다. 남은 수량을 세는 대신 ‘소장본 한 권에 현재 대출은 하나’처럼 대상마다 활성 행을 하나로 제한하는 규칙이라면, 부분 유일 인덱스로 같은 경합을 막을 수도 있습니다. 이 방식은 [도서 대출 예시로 데이터 설계를 읽은 글](/p/relational-design-reading-notes/#부분-유일-인덱스로-경쟁-조건-막기)에서 다뤘습니다.

성공한 요청은 **같은 트랜잭션 안에서** 예약 행을 만들고, 커밋이 완료된 뒤에 고객에게 확정을 알립니다. 그래야 예약 행 저장이 실패했을 때 재고 차감도 함께 취소됩니다. [PostgreSQL 격리 수준과 조건 재평가](https://www.postgresql.org/docs/current/transaction-iso.html) · [UPDATE와 RETURNING](https://www.postgresql.org/docs/current/sql-update.html)

다만 반환된 행이 없다는 결과만으로는 매진인지, 존재하지 않는 공연인지 구별할 수 없습니다. API가 둘을 구분해서 응답해야 하는지 먼저 정하고, 그 계약에 맞게 조회합니다. 네트워크가 끊겨 같은 고객이 다시 신청하는 경우는 또 다른 문제입니다. 남은 좌석이 두 개라면 같은 요청이 두 번 모두 성공할 수 있습니다. 이를 막으려면 한 번의 구매 의도를 식별하고, 이미 처리한 결과를 찾아 돌려줄 방법이 필요합니다. 같은 요청을 여러 번 받아도 한 번 처리한 것과 결과가 같은 성질을 멱등성(idempotency)이라고 합니다.

![두 psql 세션에서 마지막 좌석을 갱신한 결과. A는 잔여 수량 0 한 행과 UPDATE 1을 받았고, B는 빈 결과와 UPDATE 0을 받았다.](/img/development-notes/psql-last-seat-returning.png)

*PostgreSQL 16.14에서 재고를 한 개로 두고 두 세션으로 직접 실행한 출력입니다. A가 커밋하기 전에 B도 같은 갱신을 요청했습니다. A의 결과에 찍힌 0은 판매 뒤에 남은 수량이고, B의 ‘0 rows’는 B의 요청으로 갱신된 행이 없다는 뜻입니다. [PostgreSQL의 Read Committed 동작](https://www.postgresql.org/docs/16/transaction-iso.html#XACT-READ-COMMITTED)*

### 결제 도중 임시 예약이 만료되면

결제 전에 좌석을 잡아 두는 설계에서는 좌석 상태만 보고 판매를 확정하면 안 됩니다. Arvind Kumar가 [티켓 판매 시스템의 경합과 잠금을 다룬 글](https://codefarm0.medium.com/building-a-ticketing-system-concurrency-locks-and-race-conditions-182e0932d962)에서 설명한 설계는 임시 예약 단계와 최종 판매를 나눕니다. 지정석 A5에 적용해 봅시다. A의 임시 예약은 정오에 만료됐고, 12시 1분에 B가 그 자리를 잡았습니다. 12시 2분에 결제사에서 A의 결제 승인 통지가 도착합니다. A5의 상태만 읽으면 여전히 ‘임시 예약 중’입니다. 상태만 보고 승인하면 B가 잡은 좌석을 A에게 넘기는 셈입니다.

판매를 확정할 때는 좌석이 여전히 **이번 임시 예약**에 속하고 아직 유효한지를 같은 갱신 문장에서 검사합니다. A의 승인 통지가 이 조건을 통과하지 못하면 B의 예약은 그대로 둡니다. 그리고 A에게 실제로 청구됐는지 대조해 결제 취소나 환불을 처리합니다. 같은 승인 통지가 두 번 와도, 같은 결제 건에 대해 이미 처리한 결과를 찾아야 합니다. 이 순서를 검사하면 판매 확정, 좌석 해제, 결제 정산 중 어느 작업을 다시 시도해야 하는지가 드러납니다.

## 목록 조회가 느린 문제는 별도로 측정하기

좌석 목록이 느린 문제는 판매 경합과 따로 측정합니다. 목록을 빠르게 보여 주려고 캐시를 두더라도 판매를 확정할 때는 저장소의 현재 값으로 조건을 확인해야 합니다. 반대로 목록을 읽을 때마다 잠금을 걸면 좌석을 보기만 하는 사람까지 판매 대기열에 서게 됩니다. 그래서 목록의 응답 지연, 판매 갱신의 잠금 대기 시간, 연결 풀(connection pool)에서 연결을 기다리는 시간을 나눠 측정합니다. 재고 행 하나에 요청이 몰릴 때 연결 수만 늘리면, 연결 풀에 서 있던 줄이 DB 앞으로 옮겨 가는 데 그칠 수 있습니다. PostgreSQL에서 지금 어느 세션이 잠금을 기다리고 누가 막고 있는지 확인하는 방법은 [데이터베이스가 느릴 때 무엇부터 측정할지 다룬 글](/p/storage-latency-and-locks/)에 정리했습니다.

‘붙어 있는 빈 두 자리’를 찾는 기능은 자료구조에 따라 결과와 비용이 달라집니다. A열 5번 옆에 통로가 있고, 건너편 좌석 번호가 6번이라고 합시다. 번호에 1을 더해 옆자리를 찾는 방식은 통로를 사이에 둔 5번과 6번을 붙은 두 자리로 추천합니다. 좌석 ID를 키로 삼은 해시 맵은 6번의 상태를 빨리 찾아 주지만, 두 자리가 이웃인지는 알려 주지 않습니다.

Noah Byteforge가 [자료구조 선택을 다룬 글](https://medium.com/@noahblogwriter2025/the-12-data-structures-every-developer-should-master-before-an-interview-a5be06a5c71d)에서 비교한 그래프 표현을 적용해 봅시다. 각 좌석에 실제로 맞닿은 좌석 목록, 즉 인접 리스트(adjacency list)를 두면 5번의 이웃만 검사하면 됩니다. 좌석마다 이웃이 몇 개뿐인 배치도라면, 모든 좌석 쌍을 칸으로 두는 행렬의 공간 비용도 피할 수 있습니다. 이렇게 찾은 두 자리는 추천 후보일 뿐입니다. 결제 시점에는 두 자리가 모두 남았는지 다시 확인하고 함께 확정해야 합니다.

DB 엔진이나 JOIN 방식을 비교한다면 먼저 어떤 연산을 얼마나 자주 실행하는지, 지켜야 할 일관성과 실패 복구 조건이 같은지 적어 봅니다. 문서마다 독립적으로 바뀌는 데이터와, 같은 좌석을 두 사람이 동시에 살 수 없는 데이터는 크기가 같아도 시험해야 할 부하가 다릅니다.

정리하면, 마지막 좌석의 중복 판매는 판매 조건을 갱신 문장 안에서 확인해 막습니다. 목록 속도, 연결 수, 자료구조는 그와 별개의 문제이므로 따로 측정합니다.

## 함께 읽은 글

- **동시 쓰기와 연결 수**  [티켓 판매의 경합과 잠금 · 저자 공유 전문](https://codefarm0.medium.com/building-a-ticketing-system-concurrency-locks-and-race-conditions-182e0932d962) · [낙관적 잠금과 원자적 갱신 · 미리보기](https://blog.stackademic.com/junior-devs-rely-on-pessimistic-locks-senior-devs-prefer-optimistic-or-atomic-sql-heres-exactly-6177e3569355) · [DB 연결 풀 설정에 관한 원문 주소 · 404, 본문 미확인](https://rizqimulki.com/%EF%B8%8F-the-connection-pool-setting-that-prevents-99-of-database-crashes-according-to-real-data-c12e796f7f73)
- **자료구조와 조회 비용**  [문제에 맞는 자료구조 선택 · 저자 공유 전문](https://medium.com/@noahblogwriter2025/the-12-data-structures-every-developer-should-master-before-an-interview-a5be06a5c71d) · [여러 테이블을 결합하는 조회의 비용 · 미리보기](https://medium.com/@Krishnajlathi/forget-sql-joins-these-4-patterns-made-my-queries-10x-faster-c1b052598ba0) · [PostgreSQL 18의 성능 변화 · 미리보기](https://medium.com/@maahisoft20/postgres-18-arrives-7-features-that-will-change-your-stack-bc35f79fbe78)
- **엔진 선택에 관한 원문 주소**  [MongoDB와 PostgreSQL의 사용 사례 · 본문 미확인](https://medium.com/@ArkProtocol1/mongodbs-only-use-case-is-developers-who-don-t-understand-postgresql-d9d1130dbf80) · [MongoDB와 PostgreSQL의 운영비 비교 · 본문 미확인](https://medium.com/@ArkProtocol1/mongodb-charged-us-94k-month-postgresql-does-it-for-free-f1a521dff245)
