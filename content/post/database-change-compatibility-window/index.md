---
slug: database-change-compatibility-window
title: "DB 컬럼을 바꿀 때 구버전은 무엇을 읽고 쓸까?"
date: 2026-10-22
description: "롤링 배포 중 공존하는 코드, 긴 백필, 운영 전환 전 데이터 대조를 하나의 변경으로 설명합니다."
categories: [Software]
tags: [개발 노트]
---

대여 기간을 일 단위에서 시간 단위로 바꾸려 합니다. 새 UI에서는 36시간 같은 값도 허용하고 싶습니다. DB에 `duration_hours` 컬럼을 추가하는 일은 어렵지 않습니다. 더 어려운 질문은 “36이라는 값을 언제부터 저장해도 되는가?”입니다. 일 단위만 아는 옛 프로그램은 36시간을 정확히 읽을 수 없고, 일 단위로 되돌려 표현할 수도 없기 때문입니다. 롤링 배포 중에는 옛 프로그램과 새 프로그램이 함께 실행됩니다.

## 옛 서버가 남아 있는 동안 생기는 불일치

옛 서버가 남아 있는 동안에는 두 컬럼의 값이 서로 어긋날 수 있습니다. 기존 행의 값이 `duration_days=2`라고 합시다. 새 컬럼에 48을 채운 직후 옛 서버가 대여 기간을 3일로 바꾸면, 옛 서버는 일 컬럼만 고치므로 한 행에 3일과 48시간이 함께 남습니다. 새 컬럼이 비어 있지 않은지만 검사해서는 이 오류를 찾을 수 없습니다. 그래서 변경을 네 시점으로 나누고, 시점마다 누가 무엇을 쓰고 읽는지 정합니다.

| 시점 | 쓰기 | 읽기 | 통과 조건 |
| --- | --- | --- | --- |
| 컬럼 추가 | 옛 서버는 일 컬럼만, 새 서버는 두 컬럼을 한 트랜잭션에서 갱신 | 모든 버전이 일 값을 읽음 | 새 컬럼이 비어 있어도 기존 기능이 동작 |
| 옛 쓰기 경로 교체 | 새 서버·배치가 두 값을 함께 기록 | 계속 일 값을 읽음 | 옛 버전 서버와 예약 작업이 더는 쓰지 않음 |
| 과거 데이터 보완(백필) | 비어 있거나 어긋난 값을 현재 일수 기준으로 갱신 | 검증한 뒤 시간 값으로 전환 | 시간 = 일 × 24 |
| 호환 기간 종료 | 모든 호출자가 시간 단위를 이해 | 시간 값을 읽음 | 36시간 같은 새 값 허용 가능 |

새 버전이 두 값을 함께 쓰기로 했다고 해서, 이미 실행 중인 옛 배치가 멈추지는 않습니다. 옛 쓰기가 정말 끝났는지는 배포 기록, 작업 실행 이력, 예전 클라이언트가 DB에 직접 쓰는 경로를 각각 확인해야 알 수 있습니다. 이처럼 새 표현을 추가하고, 옮기고, 옛 표현을 걷어 내는 순서를 병행 변경(Parallel Change)이라고 부릅니다. [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)

모든 서버를 새 버전으로 바꾼 뒤에도 값이 어긋날 수 있습니다. Developer Awam이 [Laravel에서 확장·수축 마이그레이션을 진행한 글](https://medium.com/codex/zero-downtime-database-migration-in-laravel-changing-your-schema-on-a-live-production-database-6f82aa8b6343)에서는 두 컬럼에 함께 쓰는 이중 쓰기(dual write)를 모델의 저장 이벤트에 넣었습니다. 그런데 Laravel의 ORM인 Eloquent로 여러 행을 한 번에 갱신하면 행마다 저장 이벤트가 호출되지 않습니다. 운영자가 대여 정책을 한 건씩 바꿀 때는 두 값이 맞는데, 야간 일괄 갱신 뒤에만 3일·48시간 같은 행이 생긴다면 이 차이를 의심할 수 있습니다. 단건 편집과 일괄 갱신을 한 번씩 실행한 뒤 같은 행을 비교하면, 어느 경로가 새 값을 쓰지 않았는지 드러납니다.

## 빈 행과 틀린 행을 한꺼번에 찾기

시간 값이 비어 있는 행과 틀린 행은 쿼리 하나로 함께 찾을 수 있습니다. 아래는 호환 기간 동안 PostgreSQL에서 실행할 수 있는 읽기 전용 쿼리입니다. 기존 일수 컬럼에는 빈 값이 없고, 시간 컬럼은 일수에 24를 곱한 결과를 담을 수 있다고 가정합니다.

```sql
SELECT id, duration_days, duration_hours
FROM rental_plan
WHERE duration_hours IS DISTINCT FROM duration_days::bigint * 24
ORDER BY id
LIMIT 100;
```

`IS DISTINCT FROM`은 NULL도 하나의 값처럼 비교합니다. 그래서 새 값이 NULL인 행도 잡고, 3일·48시간처럼 두 값이 모두 있지만 서로 맞지 않는 행도 잡습니다. 찾은 행을 고칠 때는 미리 읽어 둔 값을 쓰지 않습니다. 2일을 읽어 두었다가 나중에 48을 쓰는 식이면, 그사이 들어온 최신 쓰기를 덮어쓸 수 있습니다. 갱신하는 순간의 현재 일수로 시간을 계산해 최신 쓰기를 보존합니다. 작업은 작은 범위씩 나눠 처리하고, 어디까지 처리했는지(재개 위치), 걸린 시간, 잠금을 기다린 시간을 기록합니다. 운영 DB에 돌리기 전에 스냅샷 복원본에서 이 시간과 잠금을 미리 재 보는 방법은 [RDS 변경을 빈 DB와 복원본에서 검증하는 글](/p/rds-migration-rehearsal/)에 정리했습니다. 검사 결과가 한 번 0건이 나왔더라도 옛 쓰기 경로가 남아 있다면 다시 어긋날 수 있습니다. [PostgreSQL의 잠금과 대기](https://www.postgresql.org/docs/current/explicit-locking.html)

![대여 기간 대조 쿼리가 찾은 두 행. 2일 행은 시간 값이 NULL로 비었고, 3일 행은 72가 필요한 자리에 48이 들어 있다.](/img/development-notes/psql-backfill-mismatches.png)

*PostgreSQL 16.14에서 예시 세 행으로 직접 실행했고, 결과에 비교할 기대 시간도 함께 표시했습니다. 3일·72시간인 정상 행은 빠졌습니다. NULL만 찾으면 ID 3의 틀린 값을 놓치고, 단순히 두 값이 다른지만 비교하면 ID 2의 빈 값을 놓칩니다. [PostgreSQL의 NULL 비교 조건](https://www.postgresql.org/docs/16/functions-comparison.html)*

## 롤백이 가능한 마지막 시점

옛 버전으로 자유롭게 되돌릴 수 있는 마지막 시점은 36시간 같은 새 값을 처음 저장하기 직전입니다. 그 전까지는 읽기를 예전 일수 컬럼으로 잠시 되돌릴 수 있습니다. 하지만 36시간이 저장된 뒤에 이를 1일이나 2일로 반올림하면 사용자와 약속한 대여 기간이 바뀝니다. 새 값을 처음 저장한 뒤부터는 시간 단위를 읽을 줄 아는 버전으로만 되돌릴 수 있습니다. 그렇지 않다면 새 입력을 막고, 이미 저장된 새 값을 따로 처리해야 합니다. 옛 컬럼을 제거하는 작업은 그보다 더 뒤에 합니다.

클러스터 이전이나 DB 업그레이드에서도 행 수와 복제 지연은 필요한 지표이지만, 새 환경이 같은 대여 기간을 계산하는지까지 확인해 주지는 않습니다. 전환을 승인하기 전 마지막으로 확인하는 표본에 24, 48뿐 아니라 36을 넣어 보면, 스키마만 바뀐 변경과 제품의 의미까지 바뀐 변경의 경계가 드러납니다. 정리하면, 컬럼 추가는 시작일 뿐입니다. 36 같은 새 값은 옛 쓰기가 모두 사라지고, 데이터 대조가 끝나고, 모든 호출자가 시간 단위를 이해한 뒤에야 받기 시작합니다.

## 함께 읽은 글

- **이중 표현과 백필**  [Laravel의 확장·수축 마이그레이션 · 저자 공유 전문](https://medium.com/codex/zero-downtime-database-migration-in-laravel-changing-your-schema-on-a-live-production-database-6f82aa8b6343) · [Spring Boot와 구버전 호환 · 미리보기](https://medium.com/@theturtlecode/zero-downtime-database-migrations-how-to-change-a-production-schema-without-breaking-your-spring-457146b12fe2) · [호환 기간과 분할 백필 · 미리보기](https://medium.com/codex/zero-downtime-database-migrations-change-a-production-schema-without-breaking-your-app-24512fc27232) · [큰 테이블의 잠금 대기와 백필 · 미리보기](https://levelup.gitconnected.com/zero-downtime-database-migrations-how-to-alter-50m-row-tables-without-locking-production-e179ce9dc23a)
- **운영 전환·변경 이력**  [Drizzle·Prisma Postgres 변경 이력 전달](https://medium.com/@usman_qb/ship-database-changes-safely-a-zero-downtime-dev-to-prod-migration-pipeline-with-next-js-3c1d7b244e3e) · [운영 중 변경 실패를 분석한 사례 · 미리보기](https://javascript.plainenglish.io/zero-downtime-database-migrations-the-strategy-that-stopped-waking-me-up-at-night-e9e1f4e101b9) · [서비스를 유지하면서 데이터 옮기기 · 미리보기](https://mdjamilkashemporosh.medium.com/zero-downtime-database-migration-how-to-change-the-engine-while-the-plane-is-flying-f4f4a86804c0) · [PostgreSQL 변경과 큰 테이블 유지보수 · 미리보기](https://githubdaily.medium.com/postgresql-19-coming-soon-maintain-200gb-tables-with-zero-downtime-new-features-at-a-glance-50f15a77cc49)
- **클러스터·데이터 검증**  [Cassandra 클러스터의 운영체제 전환 · 미리보기](https://medium.com/hepsiburadatech/zero-downtime-cluster-migration-in-apache-cassandra-6276cc47e2a2) · [Databricks 전환 전 업무 지표 검증](https://pub.towardsai.net/the-7-step-databricks-migration-checklist-every-data-team-needs-before-cutover-95c6f72ade27) · [RDS PostgreSQL 블루·그린 업그레이드 · 미리보기](https://anandtripathi5.medium.com/upgrading-postgresql-with-zero-downtime-using-blue-green-deployment-in-rds-5b60363c3239)
