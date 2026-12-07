---
slug: database-change-compatibility-window
title: "DB 컬럼을 바꿀 때 구버전은 무엇을 읽고 쓸까?"
date: 2026-10-22
description: "롤링 배포 중 공존하는 코드, 긴 백필, 운영 전환 전 데이터 대조를 하나의 변경으로 설명합니다."
categories: [Software]
tags: [개발 노트]
---

대여 기간을 일 단위에서 시간 단위로 바꿉니다. 새 UI에서는 36시간도 허용하고 싶습니다. DB에 `duration_hours` 컬럼을 추가하는 일보다 어려운 질문은 “언제 처음으로 36을 써도 되는가?”입니다. 하루나 이틀만 아는 프로그램으로 36시간을 정확히 읽거나 되돌릴 수 없기 때문입니다.

## 옛 서버가 남아 있는 동안 생기는 불일치

기존 행이 `duration_days=2`라고 합시다. 새 컬럼에 48을 채운 직후 옛 서버가 대여 기간을 3일로 바꾸면 한 행에 3일과 48시간이 공존하게 됩니다. 새 컬럼이 비어 있지 않은지만 검사하면 이 오류를 찾지 못합니다.

| 시점 | 쓰기 | 읽기 | 통과 조건 |
| --- | --- | --- | --- |
| 컬럼 추가 | 옛 서버는 일, 새 서버는 두 컬럼을 한 트랜잭션에서 갱신 | 모든 버전이 일 사용 | 새 컬럼이 비어도 기존 동작 |
| 옛 쓰기 경로 교체 | 새 서버·배치가 두 값을 함께 기록 | 계속 일 사용 | 옛 버전과 예약 작업의 쓰기 종료 |
| 과거 데이터 보완 | 누락과 불일치를 현재 일수 기준으로 갱신 | 검증 후 시간으로 전환 | 시간 = 일 × 24 |
| 호환 기간 종료 | 모든 호출자가 시간 단위를 이해 | 시간 사용 | 36시간 같은 새 값 허용 가능 |

두 값을 쓴다는 약속만으로 이미 실행 중인 옛 배치가 사라지지는 않습니다. 배포 기록, 작업 실행 이력, 예전 클라이언트가 직접 쓰는 경로를 따로 확인해야 합니다. [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)

모든 서버를 새 버전으로 교체한 뒤에도 어긋날 수 있습니다. Developer Awam의 Laravel 사례에서는 모델의 저장 이벤트에 이중 쓰기를 넣었지만, Eloquent의 일괄 갱신은 개별 모델의 저장 이벤트를 호출하지 않습니다. 대여 정책을 운영자가 한 건 바꿀 때는 두 값이 맞는데 야간 일괄 갱신 뒤에만 3일·48시간이 남는다면 이 차이를 의심할 수 있습니다. 단건 편집과 일괄 갱신을 한 번씩 실행한 뒤 같은 행을 비교하면 어느 경로가 새 값을 쓰지 않았는지 드러납니다.

## 빈 행과 틀린 행을 한꺼번에 찾기

다음은 PostgreSQL에서 호환 기간 동안 검사할 수 있는 읽기 전용 예시입니다. 기존 일수는 비어 있지 않고 시간 컬럼이 곱셈 결과를 담을 수 있다고 가정합니다.

```sql
SELECT id, duration_days, duration_hours
FROM rental_plan
WHERE duration_hours IS DISTINCT FROM duration_days::bigint * 24
ORDER BY id
LIMIT 100;
```

`IS DISTINCT FROM`은 새 값이 NULL인 행도 잡습니다. 3일·48시간처럼 두 값이 모두 있는 행도 잡습니다. 수선할 때는 과거에 읽어 둔 2일을 들고 나중에 48을 쓰는 방식이 아니라, 갱신 시점의 현재 값을 기준으로 계산하고 최신 쓰기를 덮어쓰지 않게 합니다. 작은 범위별로 처리해 재개 위치, 소요 시간, 잠금을 기다린 시간을 기록합니다. 검사에서 한 번 0건이 나온 뒤에도 옛 쓰기가 남았다면 다시 어긋날 수 있습니다. [PostgreSQL의 잠금과 대기](https://www.postgresql.org/docs/current/explicit-locking.html)

![대여 기간 대조 쿼리가 찾은 두 행. 2일 행은 시간 값이 NULL로 비었고, 3일 행은 72가 필요한 자리에 48이 들어 있다.](/img/development-notes/psql-backfill-mismatches.png)

*PostgreSQL 16.14에서 예시 세 행으로 직접 실행했고, 결과에 비교할 기대 시간도 함께 표시했습니다. 3일·72시간인 정상 행은 빠졌습니다. NULL만 찾으면 ID 3의 틀린 값을 놓치고, 단순히 두 값이 다른지만 비교하면 ID 2의 빈 값을 놓칩니다. [PostgreSQL의 NULL 비교 조건](https://www.postgresql.org/docs/16/functions-comparison.html)*

## 롤백이 가능한 마지막 시점

36시간을 받기 전에는 읽기를 예전 일수로 잠시 되돌릴 수 있습니다. 하지만 36시간을 저장한 뒤 이를 1일이나 2일로 반올림하면 원래 계약을 훼손합니다. 새 값을 처음 저장하는 시점부터는 시간 단위를 읽는 버전으로만 되돌리거나, 새 입력을 중단하고 발생한 데이터를 따로 처리해야 합니다. 옛 컬럼까지 제거하는 작업은 그보다 뒤입니다.

클러스터 이전이나 DB 업그레이드에서도 행 수와 복제 지연은 필요한 지표지만 ‘같은 대여 기간을 계산하는가’까지 확인해 주지는 않습니다. 전환 승인의 마지막 표본에 24, 48뿐 아니라 36을 넣으면, 스키마 변경과 제품 의미 변경 사이의 경계를 드러낼 수 있습니다.

## 함께 읽은 글

- **이중 표현과 백필**  [Laravel의 확장·수축 마이그레이션 · 저자 공유 전문](https://medium.com/codex/zero-downtime-database-migration-in-laravel-changing-your-schema-on-a-live-production-database-6f82aa8b6343) · [Spring Boot와 구버전 호환 · 미리보기](https://medium.com/@theturtlecode/zero-downtime-database-migrations-how-to-change-a-production-schema-without-breaking-your-spring-457146b12fe2) · [호환 기간과 분할 백필 · 미리보기](https://medium.com/codex/zero-downtime-database-migrations-change-a-production-schema-without-breaking-your-app-24512fc27232) · [큰 테이블의 잠금 대기와 백필 · 미리보기](https://levelup.gitconnected.com/zero-downtime-database-migrations-how-to-alter-50m-row-tables-without-locking-production-e179ce9dc23a)
- **운영 전환·변경 이력**  [Drizzle·Prisma Postgres 변경 이력 전달](https://medium.com/@usman_qb/ship-database-changes-safely-a-zero-downtime-dev-to-prod-migration-pipeline-with-next-js-3c1d7b244e3e) · [운영 중 변경 실패를 분석한 사례 · 미리보기](https://javascript.plainenglish.io/zero-downtime-database-migrations-the-strategy-that-stopped-waking-me-up-at-night-e9e1f4e101b9) · [서비스를 유지하면서 데이터 옮기기 · 미리보기](https://mdjamilkashemporosh.medium.com/zero-downtime-database-migration-how-to-change-the-engine-while-the-plane-is-flying-f4f4a86804c0) · [PostgreSQL 변경과 큰 테이블 유지보수 · 미리보기](https://githubdaily.medium.com/postgresql-19-coming-soon-maintain-200gb-tables-with-zero-downtime-new-features-at-a-glance-50f15a77cc49)
- **클러스터·데이터 검증**  [Cassandra 클러스터의 운영체제 전환 · 미리보기](https://medium.com/hepsiburadatech/zero-downtime-cluster-migration-in-apache-cassandra-6276cc47e2a2) · [Databricks 전환 전 업무 지표 검증](https://pub.towardsai.net/the-7-step-databricks-migration-checklist-every-data-team-needs-before-cutover-95c6f72ade27) · [RDS PostgreSQL 블루·그린 업그레이드 · 미리보기](https://anandtripathi5.medium.com/upgrading-postgresql-with-zero-downtime-using-blue-green-deployment-in-rds-5b60363c3239)
