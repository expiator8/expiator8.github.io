---
slug: database-change-compatibility-window
title: "DB 컬럼을 바꿀 때 구버전은 무엇을 읽고 쓸까?"
date: 2026-10-22
description: "롤링 배포 중 공존하는 코드, 긴 백필, 운영 전환 전 데이터 대조를 하나의 변경으로 설명합니다."
categories: [Software]
tags: [개발 노트]
---

대여 기간을 ‘일’에서 ‘시간’으로 바꾼다고 합시다. 컬럼 이름만 바꾸면 구버전은 조회에 실패합니다. 같은 숫자 컬럼을 재사용하면서 단위만 바꾸면 더 알아채기 어렵습니다. 쿼리는 성공해도 이틀이라는 기간이 두 시간으로 읽힐 수 있습니다.

## 두 표현이 함께 사는 기간

새 컬럼을 추가하고 신버전이 두 값을 일관되게 기록하도록 배포합니다. 이전 쓰기 경로가 남아 있는 동안에는 새 값이 최신이라는 보장이 없습니다. 옛 버전과 배치가 모두 교체된 뒤 누락 행을 채우고, 기존 일수가 새 시간 수와 일치하는지 확인한 다음 읽기를 전환합니다. 시간 단위의 새 값이 온전한 일수로 표현되지 않는다면, 옛 버전으로 되돌릴 수 있는 마지막 지점이 어디인지도 미리 정해야 합니다. [Laravel의 확장·수축 마이그레이션 · 미리보기](https://medium.com/codex/zero-downtime-database-migration-in-laravel-changing-your-schema-on-a-live-production-database-6f82aa8b6343) · [Spring Boot와 구버전 호환 · 미리보기](https://medium.com/@theturtlecode/zero-downtime-database-migrations-how-to-change-a-production-schema-without-breaking-your-spring-457146b12fe2) · [호환 기간과 분할 백필 · 미리보기](https://medium.com/codex/zero-downtime-database-migrations-change-a-production-schema-without-breaking-your-app-24512fc27232)

## 실제 부하에서 무엇이 기다리는가

과거 데이터를 한 트랜잭션으로 모두 고치면 잠금을 오래 잡고 실패 시 같은 일을 다시 해야 할 수 있습니다. 작은 범위로 진행률을 기록하면서 실행하고, 최신 쓰기를 덮어쓰지 않는 조건을 둡니다. 열 추가 자체가 짧은 작업이어도 이미 긴 트랜잭션이 잠금을 잡고 있다면 대기열이 생길 수 있습니다. 여러 운영 사례에서 말하는 ‘중단 없음’은 사용자가 체감하는 지연과 오류까지 측정해야 확인할 수 있는 목표입니다. [큰 테이블의 잠금 대기와 백필 · 미리보기](https://levelup.gitconnected.com/zero-downtime-database-migrations-how-to-alter-50m-row-tables-without-locking-production-e179ce9dc23a) · [운영 중 변경 실패를 분석한 사례 · 미리보기](https://javascript.plainenglish.io/zero-downtime-database-migrations-the-strategy-that-stopped-waking-me-up-at-night-e9e1f4e101b9) · [서비스를 유지하면서 데이터 옮기기 · 미리보기](https://mdjamilkashemporosh.medium.com/zero-downtime-database-migration-how-to-change-the-engine-while-the-plane-is-flying-f4f4a86804c0)

서로 다른 개발·운영 DB에 같은 이력을 적용하고 어느 시점에 실패했는지 남기는 배포 흐름도 중요합니다. 코드 환경만 되돌릴 수 있어도 변경한 데이터나 단위의 의미까지 저절로 복구되지는 않습니다. PostgreSQL 새 기능 소개는 글이 전제로 삼은 버전과 운영 버전, 실제 잠금 동작을 대조해 읽습니다. [Drizzle·Prisma Postgres 변경 이력 전달](https://medium.com/@usman_qb/ship-database-changes-safely-a-zero-downtime-dev-to-prod-migration-pipeline-with-next-js-3c1d7b244e3e) · [PostgreSQL 변경과 큰 테이블 유지보수 · 미리보기](https://githubdaily.medium.com/postgresql-19-coming-soon-maintain-200gb-tables-with-zero-downtime-new-features-at-a-glance-50f15a77cc49)

## 행 수가 같아도 실패일 수 있다

클러스터를 옮길 때는 노드 건강 상태와 복제 진행률을 별도로 관찰합니다. 데이터 플랫폼의 검증에는 읽기 권한, 증분 처리가 따라잡은 시각, 사용자가 보는 집계 결과도 포함됩니다. 예를 들어 대여 건수가 같아도 총 대여 시간이 틀렸다면 전환을 끝낼 수 없습니다. [Cassandra 클러스터의 운영체제 전환 · 미리보기](https://medium.com/hepsiburadatech/zero-downtime-cluster-migration-in-apache-cassandra-6276cc47e2a2) · [Databricks 전환 전 업무 지표 검증](https://pub.towardsai.net/the-7-step-databricks-migration-checklist-every-data-team-needs-before-cutover-95c6f72ade27) · [RDS PostgreSQL 블루·그린 업그레이드 · 미리보기](https://anandtripathi5.medium.com/upgrading-postgresql-with-zero-downtime-using-blue-green-deployment-in-rds-5b60363c3239)
