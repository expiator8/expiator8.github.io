---
slug: storage-latency-and-locks
title: "데이터베이스가 느릴 때 무엇부터 측정할까?"
date: 2026-08-19
description: "PostgreSQL의 현재 대기와 누적 실행 시간, Redis의 키 순회, MongoDB의 문서 크기를 구분합니다."
categories: ["Software"]
tags: ["PostgreSQL", "데이터베이스"]
---

요청이 느려졌을 때 평균 쿼리 시간만 보면 서로 다른 문제가 비슷하게 보입니다. 어떤 연결은 한 행의 잠금을 기다리고, 다른 연결은 짧은 SQL을 수천 번 실행할 수 있습니다. 먼저 ‘지금 무엇을 기다리는가’와 ‘관측 기간에 시간을 가장 많이 쓴 작업은 무엇인가’를 나눠 봅니다.

## 현재 대기와 누적 통계

PostgreSQL에서 아래 쿼리는 현재 DB의 다른 클라이언트 연결이 어떤 상태이고 어디서 대기하는지 요약합니다.

```sql
SELECT state, wait_event_type, wait_event, count(*) AS connections
FROM pg_stat_activity
WHERE datname = current_database()
  AND backend_type = 'client backend'
  AND pid <> pg_backend_pid()
GROUP BY state, wait_event_type, wait_event
ORDER BY connections DESC;
```

`active`인 연결도 잠금을 기다릴 수 있습니다. `idle in transaction`은 SQL이 끝났지만 트랜잭션은 열린 상태입니다. 다른 계정으로 연결한 세션의 상태까지 보려면 관측 계정에 `pg_read_all_stats` 같은 권한이 필요합니다. 열린 트랜잭션 자체로 잠금 원인이 확정되지는 않으므로, 잠금을 기다리는 세션의 PID에 `pg_blocking_pids(pid)`를 적용해 실제로 누가 막고 있는지 확인합니다. [PostgreSQL 활동 통계](https://www.postgresql.org/docs/current/monitoring-stats.html#MONITORING-PG-STAT-ACTIVITY-VIEW)

`pg_stat_statements`가 활성화되어 있다면 누적 통계도 함께 봅니다. `mean_exec_time`은 1회 평균, `calls`는 실행 횟수, `total_exec_time`은 총 실행 시간입니다. 한 번에 5ms인 SQL이 10만 번 호출되면 실행 시간의 합은 500초입니다. 누적값으로 최근 10분을 분석하려면 시작과 끝의 호출 수와 총 시간 차이를 비교하고, 두 관측 사이에 통계 초기화가 있었는지도 확인합니다. [pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html)

## 잠깐 기다리는 상태와 교착 상태

![PostgreSQL에서 대기 세션과 차단 세션을 조회한 결과. seat-B가 Lock 유형의 transactionid를 기다리고 있으며 이를 막은 세션은 seat-A다.](/img/development-notes/psql-blocking-session.png)

*같은 재고 행을 두 세션으로 갱신하고 첫 트랜잭션을 열어 둔 채, 세 번째 psql 연결에서 직접 조회했습니다. 대기 종류는 pg_stat_activity에서, 상대는 pg_blocking_pids로 찾았습니다. 이 한 행은 B가 A를 기다린다는 증거입니다. 교착 상태를 판단하려면 A도 다른 세션을 기다리는지 계속 따라가야 합니다. [PostgreSQL의 세션 정보 함수](https://www.postgresql.org/docs/16/functions-info.html#FUNCTIONS-INFO-SESSION)*

두 트랜잭션이 각각 1번과 2번 행을 잠근 뒤 상대가 가진 행을 요청하면 어느 쪽도 진행할 수 없습니다. DB는 교착 상태를 감지해 한 트랜잭션을 중단할 수 있습니다. 여러 행을 수정하는 모든 경로가 항상 작은 ID부터 잠그면 이 예시의 순환이 사라집니다. 실패 후에는 같은 트랜잭션 안에서 마지막 SQL만 반복할 수 없으므로, 이미 외부로 보낸 작업이 중복되지 않는지도 확인한 뒤 트랜잭션 전체를 재시도합니다. [PostgreSQL 교착 상태](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-DEADLOCKS)

## 저장소가 바뀌면 측정 단위도 바뀝니다

Redis에서 특정 접두사의 키를 찾을 때는 `SCAN`의 다음 커서를 이어 받아 0으로 돌아올 때까지 순회합니다. 한 번의 응답에 키가 없어도 커서가 0이 아니면 끝난 것이 아닙니다. 스캔 중 같은 키가 여러 번 나올 수 있으므로 결과 건수를 곧바로 고유 키 수로 해석하지 않습니다. [Redis SCAN](https://redis.io/docs/latest/commands/scan/)

MongoDB에서 한 문서가 커졌는지 확인하려면 해당 문서를 일찍 필터링한 뒤 집계에 `{ $project: { bytes: { $bsonSize: "$$ROOT" } } }`를 넣습니다. 결과는 그 문서의 BSON 바이트 수입니다. 압축, 인덱스, 할당된 빈 공간이 반영되는 컬렉션의 디스크 사용량과는 측정 대상이 다릅니다. [MongoDB $bsonSize](https://www.mongodb.com/docs/manual/reference/operator/aggregation/bsonSize/)
