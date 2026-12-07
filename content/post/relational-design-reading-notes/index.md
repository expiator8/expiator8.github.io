---
slug: relational-design-reading-notes
title: "테이블 관계에서 실행 계획까지, 데이터 설계 읽기"
date: 2026-12-04
description: "추적할 사실을 정하고 조회 비용과 접근 권한을 확인하는 순서로 데이터 설계 글을 읽습니다."
categories: ["Software"]
tags: ["개발 노트"]
---

도서관에서 대출일과 반납일을 기록한다면 ‘책’이라는 이름만으로는 행의 의미가 정해지지 않습니다. 같은 판본이 두 권 있을 때 어떤 실물을 빌렸는지, 과거 대출 기록까지 남겨야 하는지를 정해야 합니다. 스키마 다이어그램을 그리기 전에 이처럼 나중에 답해야 할 질문을 먼저 적어 봅니다.

## 사실 하나가 몇 행에 저장될까

한 번의 대출은 하나의 실물과 한 명의 대출자를 참조합니다. 한 이용자가 여러 권을 빌리더라도 실물 식별자를 쉼표로 이어 붙이기보다 대출을 행으로 표현하면 각각의 관계에 외래 키와 제약을 적용할 수 있습니다.

- 주문과 주문 항목을 예로 들어 한 열에 여러 식별자를 넣을 때 잃는 참조 무결성을 설명합니다. [관계 수와 외래 키 위치 · 공개 미리보기](https://medium.com/beyond-localhost/sql-database-schema-design-one-to-one-one-to-many-many-to-many-and-foreign-keys-d207960028ec)
- 여러 운영 스키마를 리뷰한 저자는 키와 정규화 규칙을 갖춘 설계라도 실제 조회와 변경이 시작된 뒤 문제가 드러날 수 있다고 설명합니다. [정규형을 갖춘 스키마도 실패하는 이유 · 공개 미리보기](https://medium.com/javarevisited/how-i-design-database-schemas-as-a-senior-developer-for-better-results-ae5cf17e575d)
- 중복을 줄이는 설계로 시작한 뒤 실제 측정에서 느린 연산이 확인됐을 때 특정 조회를 위해 중복을 도입하는 접근입니다. [정규화와 비정규화의 시점 · 공개 미리보기](https://medium.com/production-ready/how-i-design-database-schemas-that-scale-normalisation-denormalisation-and-when-to-break-the-26f2a187a678)
- 레이크하우스, 단계별 정제, 이벤트 흐름은 서로 다른 문제에 적용될 수 있습니다. 도구 이름보다 소유권과 흐름을 먼저 놓고 비교합니다. [데이터 아키텍처 패턴이 답하는 질문 · 공개 미리보기](https://medium.com/data-science-collective/the-12-data-architecture-patterns-every-data-engineer-should-master-in-2026-3598315879c0)

## 한 요청에 필요한 데이터와 권한

목록 화면이 읽을 열과 행을 정하고, 해당 사용자가 볼 수 있는 행인지도 같은 경로에서 확인합니다. 집계 SQL은 중간 결과에 사건의 이름을 붙여 두면 어떤 조건 때문에 건수가 달라졌는지 좁히기 쉽습니다.

- 여러 하위 쿼리와 시행 시점을 알기 어려운 필터 때문에 지표의 오류를 찾기 힘들었던 사례입니다. [중간 결과에 이름을 붙이는 SQL · 공개 미리보기](https://medium.com/codetodeploy/the-sql-habit-that-quietly-made-me-a-better-developer-5e6213d043ca)
- 필드가 많은 테이블에서 화면이 요구하는 몇 개의 값만 반환하는 예로 데이터베이스의 불필요한 일을 찾습니다. [SQL이 읽고 반환하는 열 줄이기 · 공개 미리보기](https://cachecowboy.medium.com/sql-tricks-every-backend-engineer-should-know-ad733c100488)
- 요청을 클라이언트에서 저장소까지 따라가며 각 계층이 막으려는 고장을 중심으로 설계 개념을 설명합니다. [요청 하나가 지나는 시스템 구성 · 공개 미리보기](https://medium.com/womenintechnology/28-core-system-design-concepts-explained-through-the-failures-they-prevent-35af0377520f)
- 인덱스를 선택하는 비용, 트랜잭션과 MVCC, 백업과 특정 시점 복구를 데이터베이스의 서로 다른 책임으로 나눕니다. [실행 계획, 동시성, 복구를 함께 읽기](https://medium.com/@abineshsiva1998/system-design-zero-to-architect-part-7-databases-data-models-schema-design-indexes-query-18984dc275ed)
- 외부 로그인 뒤 누구인지 확인하는 일과 어떤 작업을 허용할지 결정하는 일이 어떻게 다른지 설명합니다. [인증과 인가에서 답하는 질문 · 공개 미리보기](https://medium.com/@TusharKanjariya/authentication-concepts-every-developer-gets-wrong-c09ace851e8b)
- 인증된 요청이라도 그 사용자가 요청한 계정이나 리소스를 읽을 수 있는지 별도 판정이 필요하다는 사례를 다룹니다. [API에서 객체별 권한을 확인하는 이유 · 공개 미리보기](https://medium.com/codetodeploy/i-asked-100-senior-engineers-one-api-security-question-most-got-it-wrong-38bf1c3a1184)
- 중간 실패와 사용자 간 데이터 분리가 있는 작은 과제를 고르면 저장 모델과 오류 처리의 선택 이유를 연습할 수 있습니다. [백엔드 연습 문제에 실패 조건 넣기 · 공개 미리보기](https://medium.com/me-n-stack-development/stop-following-tutorials-build-these-5-backend-projects-instead-4e69a1718cbf)
