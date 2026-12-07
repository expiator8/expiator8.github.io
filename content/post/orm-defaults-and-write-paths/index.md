---
slug: orm-defaults-and-write-paths
title: "ORM의 기본값은 언제 채워질까?"
date: 2026-06-01
description: "객체를 만들 때, INSERT를 보낼 때, 데이터베이스가 행을 저장할 때의 차이를 살펴봅니다."
categories: ["Software"]
tags: ["ORM", "SQLAlchemy"]
---

실험 노트를 저장하는 프로그램에서 모든 기록에 똑같은 생성 시각이 찍혔습니다. 컬럼에 현재 시각을 기본값으로 지정했는데도 일어난 일입니다. 이런 코드를 읽을 때는 먼저 ‘누가, 언제 시계를 읽었을까?’를 따져 봅니다.

## 호출 결과와 함수는 수명이 다릅니다

일반 SQLAlchemy 선언형 모델에서 다음 두 줄은 서로 다른 기본값을 만듭니다. 예시의 `utc_now`는 호출할 때마다 UTC 현재 시각을 반환하는 함수입니다.

```python
created_at = mapped_column(DateTime(timezone=True), default=utc_now())
created_at = mapped_column(DateTime(timezone=True), default=utc_now)
```

첫 줄은 파이썬이 클래스 본문을 실행할 때 시계를 한 번 읽습니다. 두 번째 줄은 함수를 보관했다가 INSERT에 값이 빠졌을 때 호출합니다. 그러므로 두 번째 방식에서도 객체를 만든 직후와 `flush()`를 마친 뒤에 읽는 값이 다를 수 있습니다. SQLAlchemy의 데이터클래스 매핑에서 객체 생성 시점에 새 값이 필요하다면 `default_factory`가 그 역할을 맡습니다. [SQLAlchemy 기본값](https://docs.sqlalchemy.org/en/20/core/defaults.html)

| 값이 필요한 시점 | 값을 만드는 곳 | 확인할 것 |
|---|---|---|
| 객체를 생성하는 즉시 | 생성자 또는 기본값 팩터리 | 객체 두 개를 따로 만들어 값을 확인합니다. |
| ORM이 INSERT를 실행할 때 | 클라이언트 측 컬럼 기본값 | 해당 필드를 생략하고 저장한 뒤 읽습니다. |
| SQL을 직접 보내는 경우까지 | DB 컬럼의 DEFAULT | 직접 INSERT하며 해당 컬럼을 생략해 봅니다. 명시적으로 보낸 NULL은 별도 입력입니다. |

![두 SQLAlchemy 객체의 flush 전후 값. 생성 직후에는 모두 None이다. flush 뒤 선언 시점에 만든 값은 둘 다 tick-1, 행마다 호출한 함수 결과는 tick-2와 tick-3이다.](/img/development-notes/sqlalchemy-default-flush.png)

*SQLAlchemy 2.1.9의 일반 선언형 모델과 메모리 SQLite에서 직접 실행했습니다. 시계 대신 호출할 때마다 다음 번호를 주는 함수를 써서 순서가 보이게 했습니다. 두 INSERT의 frozen 값은 선언할 때 얻은 tick-1입니다. per_row에는 각 행의 INSERT를 준비할 때 얻은 값이 하나씩 들어갑니다. [SQLAlchemy의 파이썬 기본값 설명](https://docs.sqlalchemy.org/en/20/core/defaults.html#python-executed-functions)*

## 저장 경로를 바꾸면 훅도 달라집니다

Django에서 `save()`를 재정의해 제목에서 검색용 문자열을 계산했다면 `QuerySet.update()`로 제목을 일괄 수정할 때는 그 계산이 실행되지 않습니다. `update()`는 바로 SQL을 실행하며 모델의 `save()`와 `pre_save`, `post_save` 시그널을 거치지 않습니다. 두 경로의 결과를 같게 유지해야 한다면 일괄 갱신에도 계산값을 함께 전달하거나, 모든 쓰기 경로에 적용될 DB 제약이나 생성 컬럼을 검토합니다. [Django QuerySet.update](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#update)

TypeORM의 구독자에서도 같은 질문이 통합니다. `repository.update()`의 수정 이벤트에는 전달한 일부 필드만 있을 수 있습니다. 구독자가 수정 전 행이나 기본 키를 항상 받는다고 전제하면 호출자가 저장 방식을 바꾸는 순간 잘못된 값을 사용하게 됩니다. [TypeORM 구독자](https://typeorm.io/docs/listeners-and-subscribers)

## 모델 선언과 실제 테이블을 함께 확인합니다

DB에 기본값을 두기로 했다면 운영 테이블에도 그 정의가 있어야 합니다. Alembic의 `revision --autogenerate`는 비교 결과를 초안으로 만듭니다. 예를 들어 컬럼 이름 변경을 삭제와 추가로 제시할 수 있고, 서버 기본값 비교는 설정과 DB에 따라 달라집니다. 생성된 SQL이 기존 행을 보존하는지 읽고, 적용 뒤 직접 INSERT하는 경로까지 확인하면 기본값이 어느 계층에 있는지 분명해집니다. [Alembic 자동 생성 범위](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
