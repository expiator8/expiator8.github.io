---
slug: storage-latency-and-locks
title: "데이터베이스가 느릴 때 무엇부터 측정할까?"
date: 2026-08-19
description: "PostgreSQL의 현재 대기와 누적 실행 시간, Redis의 키 순회, MongoDB의 문서 크기를 구분합니다."
categories: ["Software"]
tags: ["PostgreSQL", "데이터베이스"]
---

요청이 느려졌을 때 평균 쿼리 시간만 보면 서로 다른 원인이 비슷해 보입니다. 어떤 연결은 한 행의 잠금이 풀리기를 기다리고, 다른 연결은 짧은 SQL을 수천 번 실행할 수 있습니다. 그래서 ‘지금 무엇을 기다리는가’와 ‘관측 기간에 시간을 가장 많이 쓴 작업은 무엇인가’를 나눠 봅니다.

## 현재 대기와 누적 통계

PostgreSQL에서는 지금의 대기를 `pg_stat_activity`로, 누적 실행 시간을 `pg_stat_statements`로 봅니다. 아래 쿼리는 현재 DB에 연결된 다른 클라이언트 연결을 상태와 대기 종류별로 묶어 셉니다.

```sql
SELECT state, wait_event_type, wait_event, count(*) AS connections
FROM pg_stat_activity
WHERE datname = current_database()
  AND backend_type = 'client backend'
  AND pid <> pg_backend_pid()
GROUP BY state, wait_event_type, wait_event
ORDER BY connections DESC;
```

`state`가 `active`인 연결도 실제로는 잠금을 기다리고 있을 수 있습니다. `idle in transaction`은 SQL 실행은 끝났지만 트랜잭션이 아직 열려 있는 상태입니다. 다른 계정으로 접속한 세션까지 보려면 조회하는 계정에 `pg_read_all_stats` 같은 권한이 필요합니다.

열린 트랜잭션만으로 그 세션이 잠금의 원인이라고 단정할 수는 없습니다. 기다리는 세션의 PID를 `pg_blocking_pids(pid)`에 넣어 실제로 누가 막는지 확인합니다. [PostgreSQL 활동 통계](https://www.postgresql.org/docs/current/monitoring-stats.html#MONITORING-PG-STAT-ACTIVITY-VIEW)

`pg_stat_statements`가 활성화되어 있다면 누적 통계도 함께 봅니다. `mean_exec_time`은 1회 평균 실행 시간, `calls`는 실행 횟수, `total_exec_time`은 총 실행 시간입니다. 한 번에 5ms인 SQL도 10만 번 호출되면 실행 시간의 합은 500초입니다. 누적값으로 최근 10분을 분석하려면 시작과 끝에 읽은 호출 수와 총 시간의 차이를 비교하고, 그 사이에 통계가 초기화되지 않았는지도 확인합니다. [pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html)

## 잠깐 기다리는 상태와 교착 상태

잠금을 잠깐 기다리는 상태와 교착 상태(deadlock)는 구별해야 합니다. 잠금 대기는 앞선 트랜잭션이 끝나면 풀립니다. 교착 상태는 두 트랜잭션이 서로를 기다리므로 DB가 끼어들어야 풀립니다. 아래 화면은 앞의 경우입니다. 재고 행 하나를 두 세션이 동시에 갱신할 때 두 요청이 각각 어떤 결과를 받는지는 [마지막 좌석을 두 사람이 동시에 예약하는 경우를 다룬 글](/p/storage-concurrency-and-cost/)에서 다뤘습니다.

![PostgreSQL에서 대기 세션과 차단 세션을 조회한 결과. seat-B가 Lock 유형의 transactionid를 기다리고 있으며 이를 막은 세션은 seat-A다.](/img/development-notes/psql-blocking-session.png)

*같은 재고 행을 두 세션으로 갱신하고 첫 트랜잭션을 열어 둔 채 세 번째 psql 연결에서 직접 조회했습니다. 대기 종류는 pg_stat_activity에서, 막고 있는 상대는 pg_blocking_pids로 찾았습니다. 이 한 행이 보여 주는 것은 B가 A를 기다린다는 사실뿐입니다. 교착 상태인지 판단하려면 A도 다른 세션을 기다리는지 계속 따라가야 합니다. [PostgreSQL의 세션 정보 함수](https://www.postgresql.org/docs/16/functions-info.html#FUNCTIONS-INFO-SESSION)*

두 트랜잭션이 각각 1번과 2번 행을 잠근 뒤 상대가 가진 행을 요청하면, 어느 쪽도 진행할 수 없습니다. 이것이 교착 상태입니다. DB는 교착 상태를 감지해 한 트랜잭션을 중단할 수 있습니다. 여러 행을 수정하는 모든 경로가 항상 작은 ID부터 잠그면 이 예시의 순환이 사라집니다.

중단된 뒤에는 같은 트랜잭션 안에서 마지막 SQL만 다시 실행할 수 없으므로 트랜잭션 전체를 재시도합니다. 그 전에 이미 외부로 보낸 작업이 중복되지 않는지도 확인합니다. [PostgreSQL 교착 상태](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-DEADLOCKS)

## 저장소가 바뀌면 측정 단위도 바뀝니다

다른 저장소에서는 무엇을 세는지부터 다시 확인합니다. Redis에서는 순회가 끝났는지, MongoDB에서는 무엇의 크기를 쟀는지가 중요합니다.

Redis에서 특정 접두사의 키를 찾을 때는 `SCAN`을 씁니다. `SCAN`은 응답마다 다음 커서를 돌려주고, 그 커서로 다시 호출하다가 커서가 0으로 돌아오면 순회가 끝납니다. 한 번의 응답에 키가 하나도 없어도 커서가 0이 아니면 아직 끝난 것이 아닙니다. 순회 중에 같은 키가 여러 번 나올 수 있으므로, 받은 결과 건수를 곧바로 고유 키 수로 해석하지 않습니다. [Redis SCAN](https://redis.io/docs/latest/commands/scan/)

MongoDB에서 문서 하나가 얼마나 커졌는지 보려면, 집계 파이프라인 앞쪽에서 그 문서만 걸러 낸 뒤 `{ $project: { bytes: { $bsonSize: "$$ROOT" } } }` 단계를 넣습니다. 결과는 그 문서의 BSON 바이트 수입니다. 이 값은 컬렉션이 디스크에서 차지하는 크기와 측정 대상이 다릅니다. 디스크 사용량에는 압축, 인덱스, 할당된 빈 공간이 반영되기 때문입니다. [MongoDB $bsonSize](https://www.mongodb.com/docs/manual/reference/operator/aggregation/bsonSize/)

정리하면, 데이터베이스가 느릴 때 먼저 할 일은 보고 있는 숫자가 무엇을 세는지 확인하는 것입니다. 지금의 대기와 누적 시간, 순회 한 번과 전체 순회, 문서 크기와 디스크 사용량을 구분해야 원인을 좁힐 수 있습니다.
