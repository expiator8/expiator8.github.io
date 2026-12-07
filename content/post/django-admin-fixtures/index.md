---
slug: django-admin-fixtures
title: "Django 관리자 검색을 작은 데이터로 검증하기"
date: 2026-11-19
description: "도서 목록으로 관계 필드, 관리자 검색, 개발 픽스처가 맞물리는 지점을 확인합니다."
categories: ["Software"]
tags: ["Django"]
---

사서가 저자 이름으로 책을 찾고 제목을 확인하는 화면을 만든다고 가정해 봅니다. 관리자 목록에 저자 열을 추가해도 저자 이름을 검색할 수 있는 것은 아닙니다. 어떤 값을 저장할지, 어떤 열을 표시할지, 입력한 문자열을 어떻게 비교할지는 각각 따로 결정합니다.

## 표시할 값과 찾을 값을 따로 선언하기

다음 예시는 `Book`에 `title` 필드와 `Author`를 가리키는 `author` 외래 키가 있고, 저자가 `name` 필드를 가진 모델을 전제로 합니다.

```python
from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author")
    list_select_related = ("author",)
    search_fields = ("title", "author__name")
```

`list_display`는 목록의 열을 정합니다. `list_select_related`는 이 화면에서 사용할 저자까지 함께 읽습니다. `search_fields`의 `author__name`은 관계를 따라 저자 이름과 입력을 비교합니다. 기본 검색은 대소문자를 구분하지 않는 부분 일치를 사용합니다. 서지 코드처럼 짧은 입력이 지나치게 많은 행에 맞는 필드라면 `code__exact`처럼 원하는 비교 방식을 명시할 수 있습니다. [Django ModelAdmin 설정](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/)

## 검색이 틀릴 수 있는 데이터를 남기기

정확한 제목 하나와 저자 한 명만 넣으면 제목 검색만 구현한 화면도 검사를 통과할 수 있습니다. 저자가 같고 제목은 다른 책 두 권, 제목이 일부 겹치고 저자가 다른 책 한 권을 만듭니다. 첫 저자의 이름으로 검색하면 두 권이, 공통 제목 조각으로 검색하면 서로 다른 저자의 책이 보여야 합니다. 데이터가 적어서 누락된 행을 눈으로도 확인할 수 있습니다.

`catalog` 앱의 두 모델이 예시 데이터 전부인 경우, 이 데이터를 만든 로컬 DB에서 아래처럼 필요한 모델만 내보낼 수 있습니다. 두 번째 명령은 같은 마이그레이션을 적용한 **별도의 빈 개발 DB**에 연결한 뒤 실행합니다.

```sh
python manage.py dumpdata catalog.Author catalog.Book --indent 2 -o reading-room.json
python manage.py loaddata reading-room.json
```

![Django 관리자에서 한여름을 검색하자 전체 세 권 중 제목이 다른 두 권이 같은 저자로 표시된 목록](/img/development-notes/django-admin-author-search.png)

*Django 5.2 관리자에서 예제 도서 세 권으로 직접 재현한 검색 결과입니다. 검색어 ‘한여름’은 두 제목에 모두 없지만 저자 열에는 두 번 나옵니다. 따라서 제목 검색만으로는 이 화면을 만들 수 없습니다. [Django 관리자 검색 설정](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/#django.contrib.admin.ModelAdmin.search_fields) · [Django Software Foundation 및 기여자, BSD 3-Clause](/img/development-notes/django-admin-BSD.txt)*

외래 키가 가리키는 저자도 함께 담아야 새 DB에서 관계를 복원할 수 있습니다. `loaddata`는 픽스처 값을 그대로 저장하므로 모델의 사용자 정의 `save()`가 평소에 채우던 필드도 확인합니다. 전체 DB를 내보내면 검색 재현에 필요 없는 사용자·권한까지 섞일 수 있습니다. 마이그레이션으로 자동 생성되는 권한과 콘텐츠 타입의 기본 키도 환경마다 달라질 수 있습니다. 모델 두 개로 좁힌 예시는 검색 동작이 바뀐 것인지 초기 데이터가 달라진 것인지를 구별하기 쉽습니다. [Django 픽스처](https://docs.djangoproject.com/en/5.2/topics/db/fixtures/)
