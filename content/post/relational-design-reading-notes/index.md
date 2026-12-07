---
slug: relational-design-reading-notes
title: "테이블 관계에서 실행 계획까지, 데이터 설계 읽기"
date: 2026-12-04
description: "추적할 사실을 정하고 조회 비용과 접근 권한을 확인하는 순서로 데이터 설계 글을 읽습니다."
categories: ["Software"]
tags: ["개발 노트"]
---

도서관에 같은 판본의 책이 두 권 있고, 그중 한 권은 대출 중입니다. 그 책이 반납되면 지난 대출은 이력으로 남기면서 책은 곧바로 다시 빌려줄 수 있어야 합니다. 이제 두 사서가 동시에 같은 책 한 권의 대출 버튼을 누른다고 해 봅시다. **화면에 ‘대출 가능’이라고 떠 있다는 사실만으로 두 대출 중 하나를 막을 수 있을까요?**

## 판본, 소장본, 대출 기록은 서로 다른 행입니다

판본, 소장본, 대출 기록은 각각 다른 행으로 저장합니다. 판본은 제목·저자 같은 책의 정보이고, 소장본은 도서관이 실제로 가진 책 한 권입니다. 판본을 고치는 일과 소장본을 빌려주는 일을 서로 다른 모델로 나누는 기준은 [같은 도서관 예시로 모델의 경계를 다룬 글](/p/bounded-context-and-aggregate/)에 정리했습니다. 판본 행에는 제목과 저자를, 소장본 행에는 서가에서 스캔하는 고유 바코드를 둡니다. 대출 기록 행은 소장본 한 권, 대출자 한 명, 대출 시각과 반납 시각을 가리킵니다. 제목이 같은 책 두 권은 각각 빌려줄 수 있습니다. 하지만 바코드가 같은 소장본 한 권에는 ‘아직 반납하지 않은 대출’이 최대 하나여야 합니다. 소장본 C17과 C18의 대출 기록으로 보면 다음과 같습니다.

| 소장본 | 대출자 | 반납 시각 | 허용 여부 |
|---|---|---|---|
| C17 | 민 | 어제 14시 | 이력으로 보존 |
| C17 | 지우 | NULL | 현재 대출로 허용 |
| C17 | 하늘 | NULL | 현재 대출과 충돌 |
| C18 | 하늘 | NULL | 다른 소장본이므로 허용 |

흔히 떠올리는 두 가지 유일성 제약은 모두 이 규칙과 맞지 않습니다. `UNIQUE(copy_id)`는 반납된 행까지 따지기 때문에, 민의 반납 이력이 있는 C17에 지우가 빌리는 두 번째 대출까지 막습니다. 반대로 `UNIQUE(copy_id, returned_at)`는 너무 느슨합니다. PostgreSQL은 기본적으로 NULL끼리를 같은 값으로 보지 않으므로, 반납 시각이 NULL인 행 여러 개를 허용합니다. 필요한 것은 전체 이력에서 중복을 막는 것이 아니라 **현재 대출 중인 행에만** 유일성을 적용하는 것입니다.

## 부분 유일 인덱스로 경쟁 조건 막기

두 요청이 거의 같은 순간에 들어와 결과가 처리 순서에 따라 달라지는 상황을 경쟁 조건(race condition)이라고 합니다. PostgreSQL에서는 조건에 맞는 행에만 유일성을 거는 부분 유일 인덱스(partial unique index)로 이 경쟁을 막을 수 있습니다.

```sql
CREATE UNIQUE INDEX loans_one_active_per_copy
    ON loans (copy_id)
    WHERE returned_at IS NULL;
```

여기서 `copy_id`는 NULL을 허용하지 않고 소장본 테이블을 참조한다고 가정합니다. 두 트랜잭션이 동시에 C17의 현재 대출 행을 넣는다고 합시다. 나중 INSERT의 결과는 먼저 INSERT한 트랜잭션이 어떻게 끝나느냐에 따라 정해집니다. 먼저 넣은 쪽이 커밋했다면 둘째는 유일성 위반 오류를 받습니다. 먼저 넣은 쪽이 롤백했다면 둘째가 성공할 수 있습니다. 애플리케이션은 이 인덱스의 충돌을 ‘이미 대출 중인 소장본’이라는 결과로 바꿔 처리하면 됩니다. [PostgreSQL 부분 인덱스](https://www.postgresql.org/docs/current/indexes-partial.html)

반납할 때는 아직 열려 있는 대출 행의 `returned_at`을 채웁니다. 그러면 그 행은 인덱스 조건(`returned_at IS NULL`)에서 빠지지만 이력으로는 남습니다. INSERT하기 전에 조회해서 ‘대출 중이면 거절’하는 사전 검사는 화면 안내에는 쓸 수 있습니다. 하지만 검사 직후 다른 요청이 대출을 넣는 경우까지 막아 주지는 못합니다.

대출에 성공했는데 곧바로 새로 고침한 화면이 여전히 ‘대출 가능’일 수도 있습니다. 방금 쓴 값이 아직 반영되지 않은 복제본(replica)에서 읽으면 이런 일이 생깁니다. 그래서 방금 대출을 처리한 창구는 이번 커밋이 보이는 경로로 다시 조회해야 합니다. 다른 창구의 화면에 이전 상태가 잠시 남아 있을 수는 있습니다. 그래도 두 번째 대출을 거부하는 일은 앞의 유일성 제약이 맡습니다.

## 같은 스키마라도 조회 질문이 바뀌면

유일성을 위해 만든 인덱스가 다른 조회까지 빠르게 해 주지는 않습니다. 소장본의 현재 대출자를 찾는 조회는 조건이 `copy_id = … AND returned_at IS NULL`이라 위 인덱스와 그대로 맞습니다. 반면 한 독자의 과거 대출 내역을 최근순으로 보여 주는 화면은 다른 질문입니다. 이 조회가 몇 행을 읽고 정렬에 얼마나 드는지는 SELECT 앞에 `EXPLAIN (ANALYZE, BUFFERS)`를 붙여 실행 계획으로 확인합니다. 실행 계획은 DB가 쿼리를 어떤 방법과 순서로 실행했는지 보여 주는 결과입니다. 실제 데이터 분포에서 시간이 많이 든다면 대출자와 대출 시각을 대상으로 한 인덱스를 검토합니다. [PostgreSQL 실행 계획 읽기](https://www.postgresql.org/docs/current/using-explain.html)

![실행 계획 두 개. 소장본 17의 현재 대출은 부분 인덱스 탐색을 쓰고, 독자 17의 대출 이력은 테이블을 순차 탐색한 뒤 대출일로 정렬한다.](/img/development-notes/psql-library-plans.png)

*PostgreSQL 16.14에 반납 이력 3만 행과 현재 대출 한 행을 넣고 통계를 갱신한 뒤 실행한 EXPLAIN 결과입니다. 위쪽의 Index Cond에는 소장본 번호가 보입니다. 독자 번호용 인덱스가 없는 아래쪽에서는 테이블 전체를 차례로 읽는 Seq Scan에서 Filter로 독자를 고르고, 남은 행을 Sort에서 정렬합니다. [PostgreSQL의 실행 계획 해설](https://www.postgresql.org/docs/16/using-explain.html)*

## 창구와 통계 담당자가 같은 이력을 읽을 때

같은 대출 이력이라도 창구, 통계 담당자, 독자 본인은 서로 다른 질문으로 읽습니다. 먼저 이력 속 시각이 무엇을 뜻하는지 따져야 합니다. 급여 계산에서도 나중에 소급해 입력한 수수료가 이미 지급한 급여와 서로 맞지 않는 사례가 있습니다. 도서관에서도 월요일에 반납된 책을 수요일에야 등록했다면 실제 반납일은 월요일입니다. 그런데 화요일에 왜 연체 안내가 발송됐는지까지 설명해야 한다면, 반납을 시스템에 등록한 날이 수요일이라는 정보도 함께 보존해야 합니다.

월간 대출 통계를 만들면 또 다른 질문이 생깁니다. 원본 기록을 보관하는 일과 통계용으로 정제하는 일을 나눠 두면, 집계 기준을 바꿔도 대출·반납 이력에서 월별 수치를 다시 만들 수 있습니다. 반면 방금 반납된 책을 다시 빌려줄 수 있는지는 통계가 새로 집계되기 전에 판단해야 합니다. 창구와 통계 화면이 같은 집계표를 쓰면, 통계가 늦게 갱신되는 문제가 창구의 대출 판단에까지 번집니다.

누가 이력을 읽는지도 조회 질문에 들어갑니다. Tushar Kanjariya는 [인증 개념을 설명한 글](https://medium.com/@TusharKanjariya/authentication-concepts-every-developer-gets-wrong-c09ace851e8b)에서 로그인(인증)은 요청자가 누구인지 확인하고, 권한 검사(인가)는 그 사람이 읽을 수 있는 대상을 정한다고 설명합니다. 도서관이 본인 대출만 보여 준다면, 지우로 로그인했을 때 지우의 이력은 나오고 민의 기록은 결과에서 빠지는지도 함께 검사해야 합니다.

이 설계가 맞는지는 네 동작으로 확인할 수 있습니다. 같은 판본의 서로 다른 소장본을 대출하면 둘 다 성공해야 합니다. 같은 소장본을 동시에 대출하면 하나만 커밋되어야 합니다. 반납한 뒤에는 다시 빌릴 수 있어야 하고, 앞서 끝난 대출의 대출자와 시각도 여전히 조회되어야 합니다.

동시 대출 검사에서는 C17 대출을 차례로 두 번 호출하지 않습니다. 두 DB 세션 중 첫 세션의 대출을 커밋하지 않은 채 두 번째 세션에서 대출을 시도하고, 앞에서 본 커밋·롤백 두 경우를 각각 확인합니다. 마지막 남은 하나를 두 요청이 다투는 같은 구조를 두 psql 세션으로 직접 실행한 결과는 [마지막 좌석을 두 사람이 동시에 예약하는 경우를 다룬 글](/p/storage-concurrency-and-cost/)에 있습니다.

정리하면, 화면의 ‘대출 가능’ 표시는 안내일 뿐이고 같은 책 한 권의 동시 대출을 막는 것은 현재 대출에만 걸린 유일성 제약입니다. 그 위에서 조회마다 필요한 인덱스, 이력 속 시각의 의미, 읽는 사람의 권한을 따로 확인합니다.

## 함께 읽은 글

- **모델과 관계**  [관계 수와 외래 키 위치 · 공개 미리보기](https://medium.com/beyond-localhost/sql-database-schema-design-one-to-one-one-to-many-many-to-many-and-foreign-keys-d207960028ec) · [정규형을 갖춘 스키마도 실패하는 이유 · 저자 공유 전문](https://medium.com/javarevisited/how-i-design-database-schemas-as-a-senior-developer-for-better-results-ae5cf17e575d) · [정규화와 비정규화의 시점 · 공개 미리보기](https://medium.com/production-ready/how-i-design-database-schemas-that-scale-normalisation-denormalisation-and-when-to-break-the-26f2a187a678) · [데이터 아키텍처 패턴이 답하는 질문 · 저자 공유 전문](https://medium.com/data-science-collective/the-12-data-architecture-patterns-every-data-engineer-should-master-in-2026-3598315879c0)
- **조회와 접근 권한**  [중간 결과에 이름을 붙이는 SQL · 공개 미리보기](https://medium.com/codetodeploy/the-sql-habit-that-quietly-made-me-a-better-developer-5e6213d043ca) · [SQL이 읽고 반환하는 열 줄이기 · 공개 미리보기](https://cachecowboy.medium.com/sql-tricks-every-backend-engineer-should-know-ad733c100488) · [요청 하나가 지나는 시스템 구성 · 저자 공유 전문](https://medium.com/womenintechnology/28-core-system-design-concepts-explained-through-the-failures-they-prevent-35af0377520f) · [실행 계획, 동시성, 복구를 함께 읽기](https://medium.com/@abineshsiva1998/system-design-zero-to-architect-part-7-databases-data-models-schema-design-indexes-query-18984dc275ed) · [인증과 인가에서 답하는 질문 · 저자 공유 전문](https://medium.com/@TusharKanjariya/authentication-concepts-every-developer-gets-wrong-c09ace851e8b) · [API에서 객체별 권한을 확인하는 이유 · 공개 미리보기](https://medium.com/codetodeploy/i-asked-100-senior-engineers-one-api-security-question-most-got-it-wrong-38bf1c3a1184) · [백엔드 연습 문제에 실패 조건 넣기 · 저자 공유 전문](https://medium.com/me-n-stack-development/stop-following-tutorials-build-these-5-backend-projects-instead-4e69a1718cbf)
