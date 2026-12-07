---
slug: relational-design-reading-notes
title: "테이블 관계에서 실행 계획까지, 데이터 설계 읽기"
date: 2026-12-04
description: "추적할 사실을 정하고 조회 비용과 접근 권한을 확인하는 순서로 데이터 설계 글을 읽습니다."
categories: ["Software"]
tags: ["개발 노트"]
---

도서관에 같은 판본이 두 권 있고 한 권은 대출 중입니다. 누군가 반납한 순간에는 예전 대출을 이력에 남기면서 그 책을 다시 빌려줄 수 있어야 합니다. 이제 두 사서가 동시에 같은 책의 대출 버튼을 누른다고 해봅시다. **화면에 ‘대출 가능’이라고 뜬 사실만으로 두 대출 중 하나를 막을 수 있을까요?**

## 판본과 실물과 대출 기록은 서로 다른 행입니다

판본에는 제목과 저자를, 실물에는 서가에서 스캔하는 고유 바코드를 둡니다. 대출 기록은 실물 한 권, 대출자 한 명, 대출·반납 시각을 가리킵니다. 제목이 같은 책 두 권은 각각 빌려줄 수 있지만 바코드가 같은 실물 한 권에는 ‘아직 반납하지 않은 대출’이 최대 하나여야 합니다.

| 실물 | 대출자 | 반납 시각 | 허용 여부 |
|---|---|---|---|
| C17 | 민 | 어제 14시 | 이력으로 보존 |
| C17 | 지우 | NULL | 현재 대출로 허용 |
| C17 | 하늘 | NULL | 현재 대출과 충돌 |
| C18 | 하늘 | NULL | 다른 실물이므로 허용 |

`UNIQUE(copy_id)`는 반납된 행까지 제약해 두 번째 대출을 막습니다. PostgreSQL의 기본 NULL 처리에서 `UNIQUE(copy_id, returned_at)`는 반대로 반납 시각이 NULL인 행 여러 개를 허용합니다. 필요한 조건은 전체 이력에서 중복을 막는 것이 아니라 **현재 대출인 행에만** 유일성을 적용하는 것입니다.

## 부분 유일 인덱스로 경쟁 조건 막기

```sql
CREATE UNIQUE INDEX loans_one_active_per_copy
    ON loans (copy_id)
    WHERE returned_at IS NULL;
```

`copy_id`는 NULL을 허용하지 않고 실물 테이블을 참조한다고 가정합니다. 두 트랜잭션이 C17에 현재 대출을 넣으면, 먼저 성공한 트랜잭션의 종료 결과에 따라 다른 쪽의 INSERT가 결정됩니다. 먼저 커밋했다면 둘째는 유일성 위반을 받습니다. 먼저 롤백했다면 둘째가 성공할 수 있습니다. 애플리케이션에서는 이 인덱스의 충돌을 ‘이미 대출된 실물’로 처리할 수 있습니다. [PostgreSQL 부분 인덱스](https://www.postgresql.org/docs/current/indexes-partial.html)

반납할 때는 열려 있는 대출 한 행의 `returned_at`을 채웁니다. 그 행은 인덱스 조건에서 빠지고 이력에는 남습니다. 매번 조회해 ‘대출 중이면 거절’하는 선행 검사는 화면 안내에 쓸 수 있지만, 검사 직후 다른 요청이 들어오는 경우까지 보장해 주지는 않습니다.

대출에 성공했는데 곧바로 새로 고침한 화면이 여전히 ‘대출 가능’일 수도 있습니다. Alina Kovtun은 막 쓴 값을 지연된 복제본에서 읽는 경우를 예로 듭니다. 방금 대출을 처리한 창구에서는 이번 커밋이 보이는 경로로 다시 조회해야 합니다. 다른 창구에 이전 화면이 잠시 남아 있더라도 두 번째 대출을 거부하는 책임은 앞의 유일성 제약에 있습니다.

## 같은 스키마라도 조회 질문이 바뀌면

현재 대출자를 찾는 조건은 `copy_id = … AND returned_at IS NULL`이어서 위 인덱스와 맞습니다. 한 독자의 과거 대출 내역을 최근순으로 보는 화면은 다른 질문입니다. 이때 읽는 행 수와 정렬 비용을 `EXPLAIN (ANALYZE, BUFFERS)`를 붙인 SELECT로 확인합니다. 실제 데이터 분포에서 시간이 많이 든다면 대출자와 대출 시각을 대상으로 한 인덱스를 검토합니다. 실물별 유일성을 보장한다는 사실만으로 독자별 이력 조회도 빨라지지는 않습니다. [PostgreSQL 실행 계획 읽기](https://www.postgresql.org/docs/current/using-explain.html)

![실행 계획 두 개. 실물 17의 현재 대출은 부분 인덱스 탐색을 쓰고, 독자 17의 대출 이력은 테이블을 순차 탐색한 뒤 대출일로 정렬한다.](/img/development-notes/psql-library-plans.png)

*PostgreSQL 16.14에 반납 이력 3만 행과 현재 대출 한 행을 넣고 통계를 갱신한 뒤 실행한 EXPLAIN 결과입니다. 위쪽의 Index Cond에는 실물 번호가 보입니다. 독자 번호용 인덱스가 없는 아래쪽에서는 Seq Scan의 Filter로 독자를 고르고, 남은 행을 Sort에서 정렬합니다. [PostgreSQL의 실행 계획 해설](https://www.postgresql.org/docs/16/using-explain.html)*

## 창구와 통계 담당자가 같은 이력을 읽을 때

이력을 볼 때는 시각의 의미도 따져야 합니다. Vinod Pal은 소급 입력한 수수료와 이미 지급한 급여가 서로 들어맞지 않는 사례를 듭니다. 도서관에서도 월요일에 반납한 책을 수요일에 뒤늦게 등록하면 월요일이 실제 반납일입니다. 화요일에 왜 연체 안내가 발송됐는지까지 설명해야 한다면, 반납 사실을 시스템에 등록한 수요일이라는 정보도 보존해야 합니다.

월간 대출 통계까지 만들면 또 다른 질문이 생깁니다. Rohan Mistry의 소매 플랫폼 예시는 원본을 보관하는 일과 통계용으로 정제하는 일을 나눕니다. 도서관도 집계 기준을 바꾸면 대출·반납 이력에서 월별 수치를 다시 만들 수 있습니다. 반면 방금 반납한 책을 다시 대출할 수 있는지는 통계가 새로 집계되기 전에 결정해야 합니다. 두 화면에 같은 집계표를 쓰면 통계의 갱신 지연이 창구의 대출 판단으로 번집니다.

누가 이력을 읽는지도 조회 질문에 포함됩니다. Tushar Kanjariya의 설명에서 로그인은 요청자를 식별하고, 권한 검사는 그 사람이 읽을 수 있는 대상을 결정합니다. 도서관이 본인 대출만 보여 준다면 지우로 로그인했을 때 지우의 이력이 나오는지, 민의 기록은 결과에서 제외되는지도 함께 검사해야 합니다.

이 설계가 맞는지는 네 동작으로 확인할 수 있습니다. 같은 판본의 서로 다른 실물 대출은 둘 다 성공해야 합니다. 같은 실물의 동시 대출은 하나만 커밋되어야 합니다. 반납 후 다시 빌릴 수 있어야 하고, 앞서 끝난 대출의 대출자와 시각도 여전히 조회되어야 합니다.

Gopi C K가 마지막 재고 한 개를 예로 들어 강조한 것은 두 요청을 실제로 겹치게 하는 검사입니다. C17의 대출을 두 번 차례로 호출하는 것만으로는 부족합니다. 서로 다른 DB 세션에서 첫 대출 트랜잭션을 열어 둔 동안 두 번째 대출을 시도하고, 첫 세션을 커밋하는 경우와 롤백하는 경우를 각각 확인합니다.

## 함께 읽은 글

- **모델과 관계**  [관계 수와 외래 키 위치 · 공개 미리보기](https://medium.com/beyond-localhost/sql-database-schema-design-one-to-one-one-to-many-many-to-many-and-foreign-keys-d207960028ec) · [정규형을 갖춘 스키마도 실패하는 이유 · 저자 공유 전문](https://medium.com/javarevisited/how-i-design-database-schemas-as-a-senior-developer-for-better-results-ae5cf17e575d) · [정규화와 비정규화의 시점 · 공개 미리보기](https://medium.com/production-ready/how-i-design-database-schemas-that-scale-normalisation-denormalisation-and-when-to-break-the-26f2a187a678) · [데이터 아키텍처 패턴이 답하는 질문 · 저자 공유 전문](https://medium.com/data-science-collective/the-12-data-architecture-patterns-every-data-engineer-should-master-in-2026-3598315879c0)
- **조회와 접근 권한**  [중간 결과에 이름을 붙이는 SQL · 공개 미리보기](https://medium.com/codetodeploy/the-sql-habit-that-quietly-made-me-a-better-developer-5e6213d043ca) · [SQL이 읽고 반환하는 열 줄이기 · 공개 미리보기](https://cachecowboy.medium.com/sql-tricks-every-backend-engineer-should-know-ad733c100488) · [요청 하나가 지나는 시스템 구성 · 저자 공유 전문](https://medium.com/womenintechnology/28-core-system-design-concepts-explained-through-the-failures-they-prevent-35af0377520f) · [실행 계획, 동시성, 복구를 함께 읽기](https://medium.com/@abineshsiva1998/system-design-zero-to-architect-part-7-databases-data-models-schema-design-indexes-query-18984dc275ed) · [인증과 인가에서 답하는 질문 · 저자 공유 전문](https://medium.com/@TusharKanjariya/authentication-concepts-every-developer-gets-wrong-c09ace851e8b) · [API에서 객체별 권한을 확인하는 이유 · 공개 미리보기](https://medium.com/codetodeploy/i-asked-100-senior-engineers-one-api-security-question-most-got-it-wrong-38bf1c3a1184) · [백엔드 연습 문제에 실패 조건 넣기 · 저자 공유 전문](https://medium.com/me-n-stack-development/stop-following-tutorials-build-these-5-backend-projects-instead-4e69a1718cbf)
