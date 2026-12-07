---
slug: list-queries-and-input-bounds
title: "목록 API에서 행이 늘 때 쿼리도 늘어나는 이유"
date: 2026-07-27
description: "도서 목록을 예로 들어 Django의 관계 조회와 집계를 고르고, API에서 한 번에 읽을 행 수를 제한합니다."
categories: ["Software"]
tags: ["Django", "FastAPI"]
---

책 제목, 출판사 이름, 서평 수를 보여 주는 목록이 있습니다. 책 한 권만 보여 줄 때는 빠른데, 50권을 보여 주면 갑자기 느려집니다. 이때 먼저 두 경우를 구분합니다. 쿼리 한 번이 느린 경우와, 작은 쿼리가 책마다 반복되는 경우입니다. 뒤의 경우는 목록 쿼리 1번에 행마다 N번이 더해진다는 뜻에서 흔히 N+1 쿼리 문제라고 부릅니다.

## 화면에 보일 값에서 쿼리를 고릅니다

어떤 조회 방법을 쓸지는 화면에 보여 줄 값이 정합니다. `Book.publisher`는 출판사 한 곳을 가리키는 외래 키이고, `reviews`는 책에 달린 여러 서평을 가리키는 역방향 관계라고 가정합니다. 출판사 이름과 서평 수만 필요하다면, 출판사까지 JOIN하고 서평 수를 같은 쿼리에서 집계하는 다음 조회 하나로 충분합니다.

```python
from django.db.models import Count

books = (
    Book.objects.select_related("publisher")
    .annotate(review_count=Count("reviews"))
    .order_by("title", "pk")[:50]
)

for book in books:
    print(book.title, book.publisher.name, book.review_count)
```

화면이 서평 수가 아니라 서평 목록까지 보여 줘야 한다면 개수만 세는 방식으로는 부족합니다. 이때는 `prefetch_related("reviews")`를 씁니다. 목록에 나온 책들의 서평을 한 번에 읽어 온 뒤 메모리에서 각 책과 연결하는 방식입니다. 공개 서평만 보여 줄 때는 처음부터 `Prefetch`에 필터를 넣고, 결과를 `to_attr`로 지정한 속성에 받습니다. 미리 읽어 둔 뒤에 각 책에서 `book.reviews.filter(...)`를 호출하면 새로운 쿼리가 생깁니다. 서평이 있는지만 보여 주는 화면이라면 `Exists`로 질문의 범위를 더 줄일 수 있습니다. [Django 관계 조회](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#prefetch-related)

## 결과를 소비하는 곳까지 셉니다

쿼리 수는 조회식을 만드는 줄이 아니라, 결과를 실제로 읽는 곳까지 포함해 세어야 합니다. QuerySet은 만들 때가 아니라 보통 실제로 순회할 때 평가되기 때문입니다. 조회식을 만드는 한 줄만 감싸서 시간을 재면, 템플릿이나 직렬화기가 각 행의 관계를 읽으며 보낸 쿼리를 놓칩니다.

Django의 `assertNumQueries`나 `CaptureQueriesContext` 안에서 목록 전체를 순회하고, 출력할 필드까지 읽습니다. 같은 모양의 데이터에서 책을 1권에서 20권으로 늘렸을 때 쿼리 수가 따라 늘어나는지가 좋은 단서입니다. 관리자 목록의 계산 열에도 같은 방법을 쓸 수 있습니다. [Django 쿼리 수 검사](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#django.test.TransactionTestCase.assertNumQueries)

![도서를 1·5·10·20권 읽을 때 개별 관계 조회는 3·11·21·41회, JOIN과 서평 수 집계를 결합한 조회는 모든 표본에서 1회를 기록한 그래프와 표](/img/development-notes/django-related-query-counts.png)

*Django 5.2와 SQLite로 두 조회를 직접 실행해 재현한 결과입니다. 개별 관계 조회에서는 목록 쿼리 한 번에 출판사 조회와 서평 수 조회가 책마다 한 번씩 더해집니다. 그래서 20권이면 41회가 됩니다. 같은 값을 JOIN과 집계로 읽으면 한 번입니다. 세로축의 단위는 실행한 SQL 문장의 수입니다.*

쿼리 수가 일정해도, 응답 하나가 모든 책과 서평을 메모리에 올리면 여전히 느릴 수 있습니다. 그래서 한 번에 돌려줄 목록 크기의 상한을 API 입력에서 검사하고, 그 제한을 실제 조회에도 적용합니다. 예를 들어 FastAPI에서는 `limit: Annotated[int, Query(ge=1, le=50)] = 20`으로 선언하면 1~50 사이의 정수만 받습니다. 이 경우 기본 검증에서 0이나 51은 요청 오류가 되고, 값을 생략하면 조회 코드가 20을 받습니다. 상한보다 많은 행을 다음 페이지로 이어 읽게 할 때 페이지 경계를 어떻게 정할지는 [목록 API의 페이지 계약을 다룬 글](/p/api-shapes-and-pagination/)에서 다뤘습니다. [FastAPI 숫자 범위 검증](https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/)

정리하면, 목록이 느려질 때는 책이 늘수록 쿼리 수도 늘어나는지, 응답 하나가 읽을 행 수에 상한이 있는지를 함께 확인합니다. 앞의 것은 화면에 필요한 값에 맞는 조회로, 뒤의 것은 API 입력 검증으로 막습니다.
