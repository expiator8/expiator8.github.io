---
slug: orm-defaults-and-write-paths
title: "ORM의 기본값은 언제 채워질까?"
date: 2026-06-01
description: "객체를 만들 때, INSERT를 보낼 때, 데이터베이스가 행을 저장할 때의 차이를 살펴봅니다."
categories: ["Software"]
tags: ["ORM", "SQLAlchemy"]
---

실험 노트를 저장하는 프로그램에서 모든 기록에 똑같은 생성 시각이 찍혔습니다. 생성 시각 컬럼의 기본값을 현재 시각으로 지정해 두었는데도 그랬습니다. 이런 코드를 읽을 때는 먼저 ‘누가, 언제 시계를 읽었을까?’를 따져 봅니다.

## 호출 결과와 함수는 수명이 다릅니다

기본값에 함수의 호출 결과를 넣으면 값은 한 번만 만들어지고, 함수 자체를 넣으면 저장할 때마다 새로 만들어집니다. 일반 SQLAlchemy 선언형 모델에서 다음 두 줄을 비교해 봅시다. 예시의 `utc_now`는 호출할 때마다 UTC 현재 시각을 반환하는 함수입니다.

```python
created_at = mapped_column(DateTime(timezone=True), default=utc_now())
created_at = mapped_column(DateTime(timezone=True), default=utc_now)
```

첫 줄은 괄호가 붙어 있으므로 파이썬이 클래스 본문을 실행할 때 시계를 한 번 읽고, 그 값을 모든 행에 씁니다. 두 번째 줄은 함수 자체를 보관해 두었다가, INSERT에 이 컬럼 값이 빠져 있을 때마다 호출합니다.

다만 두 번째 방식도 객체를 만드는 순간 값을 채우지는 않으므로, 객체를 만든 직후와 `flush()`(세션의 변경을 커밋 전에 DB로 보내는 단계)를 마친 뒤에 읽는 값이 다를 수 있습니다. SQLAlchemy의 데이터클래스 매핑을 쓰면서 객체를 생성하는 순간 새 값이 필요하다면 `default_factory`를 씁니다. [SQLAlchemy 기본값](https://docs.sqlalchemy.org/en/20/core/defaults.html)

값이 필요한 시점에 따라 기본값을 둘 곳도 달라집니다.

| 값이 필요한 시점 | 값을 만드는 곳 | 확인할 것 |
|---|---|---|
| 객체를 생성하는 즉시 | 생성자 또는 기본값 팩터리 | 객체 두 개를 따로 만들어 값을 확인합니다. |
| ORM이 INSERT를 실행할 때 | 클라이언트 측 컬럼 기본값 | 해당 필드를 생략하고 저장한 뒤 읽습니다. |
| SQL을 직접 보내는 경우까지 | DB 컬럼의 DEFAULT | 해당 컬럼을 생략하고 직접 INSERT해 봅니다. 명시적으로 보낸 NULL은 생략과 다른 입력입니다. |

![두 SQLAlchemy 객체의 flush 전후 값. 생성 직후에는 모두 None이다. flush 뒤 선언 시점에 만든 값은 둘 다 tick-1, 행마다 호출한 함수 결과는 tick-2와 tick-3이다.](/img/development-notes/sqlalchemy-default-flush.png)

*SQLAlchemy 2.1.9의 일반 선언형 모델과 메모리 SQLite에서 직접 실행했습니다. 시계 대신 호출할 때마다 다음 번호를 주는 함수를 써서 호출 순서가 보이게 했습니다. 호출 결과를 기본값으로 둔 frozen 열은 두 INSERT 모두 선언할 때 얻은 tick-1입니다. 함수를 기본값으로 둔 per_row 열에는 각 행의 INSERT를 준비할 때 얻은 값이 하나씩 들어갑니다. [SQLAlchemy의 파이썬 기본값 설명](https://docs.sqlalchemy.org/en/20/core/defaults.html#python-executed-functions)*

## 저장 경로를 바꾸면 훅도 달라집니다

같은 테이블에 쓰더라도 어떤 API로 쓰느냐에 따라 실행되는 훅(hook)이 다릅니다. Django에서 모델의 `save()`를 재정의해, 제목으로 검색용 문자열을 계산한다고 합시다. 이때 `QuerySet.update()`로 여러 행의 제목을 한꺼번에 고치면 그 계산은 실행되지 않습니다. `update()`는 SQL을 바로 실행하고, 모델의 `save()`나 `pre_save`·`post_save` 시그널을 거치지 않기 때문입니다. 두 경로의 결과를 같게 유지하려면 일괄 갱신할 때도 계산한 값을 함께 넘깁니다. 또는 어느 경로로 쓰든 적용되는 DB 제약이나 생성 컬럼(generated column)을 검토합니다. [Django QuerySet.update](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#update)

TypeORM의 구독자(subscriber)에도 같은 문제가 있습니다. `repository.update()`로 수정하면, 구독자가 받는 수정 이벤트에는 호출자가 넘긴 일부 필드만 들어 있을 수 있습니다. 구독자가 수정 전 행이나 기본 키를 항상 받는다고 가정하고 작성됐다면, 호출자가 저장 방식을 바꾸는 순간 잘못된 값을 쓰게 됩니다. [TypeORM 구독자](https://typeorm.io/docs/listeners-and-subscribers)

## 모델 선언과 실제 테이블을 함께 확인합니다

DB에 기본값을 두기로 했다면 모델뿐 아니라 운영 테이블에도 그 정의가 있어야 합니다. Alembic의 `revision --autogenerate`는 모델과 DB를 비교해 마이그레이션 초안을 만들 뿐입니다. 예를 들어 컬럼 이름 변경을 ‘컬럼 삭제와 추가’로 제안할 수 있습니다. 서버 기본값(server default)의 차이를 비교하는지도 설정과 DB에 따라 다릅니다. 생성된 SQL이 기존 행을 보존하는지 직접 읽고, 적용한 뒤에는 SQL로 직접 INSERT하는 경로까지 확인합니다. [Alembic 자동 생성 범위](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)

정리하면, 기본값이 언제 채워지는지는 값을 만드는 코드가 객체 생성, ORM의 INSERT, DB의 DEFAULT 중 어디에 있는지로 정해집니다. 그 계층을 거치지 않는 쓰기 경로가 있는지도 함께 확인합니다.
