---
slug: list-queries-and-input-bounds
title: "목록 API에서 행이 늘 때 쿼리도 늘어나는 이유"
date: 2026-07-27
description: "도서 목록을 예로 들어 Django의 관계 조회와 집계를 고르고, API에서 한 번에 읽을 행 수를 제한합니다."
categories: ["Software"]
tags: ["Django", "FastAPI"]
---

책 제목, 출판사 이름, 서평 수를 보여 주는 목록이 있습니다. 책 한 권에서는 빠르지만 50권을 보여 주면 갑자기 느려집니다. 이때 한 번의 쿼리가 느린지, 작은 쿼리를 책마다 반복하는지부터 구분합니다.

## 화면에 보일 값에서 쿼리를 고릅니다

`Book.publisher`는 출판사 한 곳을 가리키는 외래 키이고 `reviews`는 책에 달린 여러 서평의 역방향 관계라고 가정합니다. 다음 조회는 출판사까지 JOIN하고 서평 수를 같은 쿼리에서 집계합니다.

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

화면이 서평 본문 세부 목록까지 요구한다면 개수만 계산하는 방식으로는 부족합니다. `prefetch_related("reviews")`로 책 묶음에 속한 서평을 한 번에 읽고 메모리에서 연결할 수 있습니다. 공개 서평만 쓸 때는 처음부터 `Prefetch`에 필터를 넣고 `to_attr`로 결과를 받습니다. 미리 읽은 뒤 각 책에서 `book.reviews.filter(...)`를 호출하면 새로운 쿼리가 생깁니다. 존재 여부만 보여 주는 화면이라면 `Exists`로 질문의 범위를 더 줄일 수 있습니다. [Django 관계 조회](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#prefetch-related)

## 결과를 소비하는 곳까지 셉니다

QuerySet은 보통 실제 순회할 때 평가됩니다. 조회식을 만드는 한 줄만 감싸서 시간을 재면 템플릿이나 직렬화기가 각 행의 관계를 읽으며 낸 쿼리를 놓칩니다. Django의 `assertNumQueries`나 `CaptureQueriesContext` 안에서 목록 전체를 순회하고 출력 필드를 읽습니다. 같은 데이터 모양에서 책을 1권에서 20권으로 늘렸을 때 쿼리 수가 따라 늘어나는지가 좋은 단서입니다. 관리자 목록의 계산 열에도 같은 방법을 쓸 수 있습니다. [Django 쿼리 수 검사](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#django.test.TransactionTestCase.assertNumQueries)

![도서를 1·5·10·20권 읽을 때 개별 관계 조회는 3·11·21·41회, JOIN과 서평 수 집계를 결합한 조회는 모든 표본에서 1회를 기록한 그래프와 표](/img/development-notes/django-related-query-counts.png)

*Django 5.2와 SQLite로 두 조회를 직접 실행해 재현한 결과입니다. 목록 쿼리 한 번에 출판사 조회와 서평 수 조회가 책마다 한 번씩 더해져 20권에서 41회가 됩니다. 같은 값을 JOIN과 집계로 읽으면 한 번입니다. 세로축의 단위는 실행한 SQL 문장의 수입니다.*

쿼리 수가 일정해도 응답 하나가 모든 책과 서평을 메모리에 올리면 느릴 수 있습니다. 목록 크기의 상한을 API 입력에서 검사하고 그 제한을 실제 조회에도 전달합니다. 예를 들어 FastAPI에서는 `limit: Annotated[int, Query(ge=1, le=50)] = 20`으로 1~50의 정수를 받도록 선언할 수 있습니다. 이 경우 기본 검증에서 0이나 51은 요청 오류가 되고, 생략하면 조회 코드가 20을 받습니다. [FastAPI 숫자 범위 검증](https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/)
