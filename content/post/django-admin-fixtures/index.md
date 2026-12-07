---
slug: django-admin-fixtures
title: "Django 관리자 검색을 작은 데이터로 검증하기"
date: 2026-11-19
description: "도서 목록으로 관계 필드, 관리자 검색, 개발 픽스처가 맞물리는 지점을 확인합니다."
categories: ["Software"]
tags: ["Django"]
---

사서가 Django 관리자(admin) 화면에서 저자 이름으로 책을 찾고 제목을 확인한다고 가정해 봅니다. 관리자 목록에 저자 열을 추가했다고 해서 저자 이름으로 검색할 수 있게 되지는 않습니다. 어떤 값을 저장할지, 목록에 어떤 열을 보여 줄지, 입력한 검색어를 어떻게 비교할지는 각각 따로 정해야 합니다.

## 표시할 값과 찾을 값을 따로 선언하기

Django 관리자에서는 목록에 보여 줄 열과 검색할 필드를 서로 다른 설정으로 선언합니다. 다음 예시는 `Book`에 `title` 필드와 `Author`를 가리키는 `author` 외래 키가 있고, 저자는 `name` 필드를 가진다고 전제합니다.

```python
from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author")
    list_select_related = ("author",)
    search_fields = ("title", "author__name")
```

`list_display`는 목록에 보일 열을 정합니다. `list_select_related`는 목록을 읽을 때 이 화면에 표시할 저자까지 함께 읽게 합니다. `search_fields`의 `author__name`은 외래 키를 따라가 저자 이름과 검색어를 비교하라는 뜻입니다. 기본 검색은 대소문자를 구분하지 않는 부분 일치를 사용합니다. 서지 코드처럼 짧은 검색어가 너무 많은 행과 일치하는 필드라면, `code__exact`처럼 비교 방식을 직접 지정할 수 있습니다. [Django ModelAdmin 설정](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/)

## 검색이 틀릴 수 있는 데이터를 남기기

검증용 데이터에는 구현이 잘못됐다면 틀린 결과가 나오도록 만드는 행을 일부러 넣습니다. 정확한 제목 하나와 저자 한 명만 넣으면, 제목 검색만 구현한 화면도 검사를 통과할 수 있습니다. 그래서 책 세 권을 만듭니다. 저자가 같고 제목이 다른 책 두 권, 그리고 제목 일부가 겹치지만 저자가 다른 책 한 권입니다. 첫 저자의 이름으로 검색하면 두 권이 나와야 합니다. 공통 제목 조각으로 검색하면 저자가 서로 다른 책들이 나와야 합니다. 데이터가 적으니 빠진 행이 있으면 눈으로도 바로 확인할 수 있습니다.

이 데이터는 픽스처(fixture), 즉 다른 DB에 다시 넣을 수 있는 데이터 파일로 남겨 둡니다. `catalog` 앱의 두 모델이 예시 데이터의 전부라면, 데이터를 만든 로컬 DB에서 아래처럼 필요한 모델만 내보낼 수 있습니다. 두 번째 명령은 같은 마이그레이션을 적용한 **별도의 빈 개발 DB**에 연결한 뒤 실행합니다.

```sh
python manage.py dumpdata catalog.Author catalog.Book --indent 2 -o reading-room.json
python manage.py loaddata reading-room.json
```

![Django 관리자에서 한여름을 검색하자 전체 세 권 중 제목이 다른 두 권이 같은 저자로 표시된 목록](/img/development-notes/django-admin-author-search.png)

*Django 5.2 관리자에서 예제 도서 세 권으로 직접 재현한 검색 결과입니다. 검색어 ‘한여름’은 두 책의 제목 어디에도 없지만 저자 열에는 두 번 나옵니다. 저자 이름으로 찾은 결과이므로, 제목만 검색하는 구현으로는 이 화면을 만들 수 없습니다. [Django 관리자 검색 설정](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/#django.contrib.admin.ModelAdmin.search_fields) · [Django Software Foundation 및 기여자, BSD 3-Clause](/img/development-notes/django-admin-BSD.txt)*

픽스처에는 외래 키가 가리키는 저자도 함께 담아야 새 DB에서 책과 저자의 관계를 복원할 수 있습니다. `loaddata`는 픽스처의 값을 그대로 저장합니다. 그래서 모델의 사용자 정의 `save()`가 평소에 채우던 필드가 픽스처에 들어 있는지도 확인합니다.

전체 DB를 내보내면 검색 재현에 필요 없는 사용자·권한 데이터까지 섞일 수 있습니다. 마이그레이션이 자동으로 만드는 권한과 콘텐츠 타입은 기본 키가 환경마다 다를 수도 있습니다. 모델 두 개로 좁힌 예시를 쓰면, 결과가 달라졌을 때 검색 동작이 바뀐 것인지 초기 데이터가 달라진 것인지 구별하기 쉽습니다. [Django 픽스처](https://docs.djangoproject.com/en/5.2/topics/db/fixtures/)

정리하면, 관리자 검색은 표시할 열과 검색할 필드를 따로 선언하고, 잘못 구현했다면 틀린 결과가 나올 작은 데이터로 확인합니다. 그 데이터를 필요한 모델만 담은 픽스처로 남기면 다른 개발 DB에서도 같은 검증을 되풀이할 수 있습니다.
