---
slug: search-postings
title: "두 단어가 모두 있는 문서와 문구가 일치하는 문서"
date: 2026-10-29
description: "공백으로 나눈 작은 역색인에 단어 위치를 더해 구문 검색의 결과가 달라지는 이유를 확인했습니다."
categories: [Software]
tags: [개발 노트]
---

검색창에 ‘로그 관리’를 넣었는데 ‘관리 화면에서 로그 읽기’가 상단에 나옵니다. 관련 문서이기는 하지만 단어를 순서대로 붙여 쓴 글부터 보여 주고 싶었습니다. 검색어가 포함된 문서 번호만 저장하면 이 차이를 알아낼 수 있을까요?

## 문서에서 단어로 향하던 표를 뒤집었다

세 문서를 공백으로 나눈 뒤 각 단어가 어느 문서의 몇 번째 위치에서 나타났는지 적었습니다. Elasticsearch에서 쓰는 역색인의 원리를 확인하기 위해 조사 처리와 동의어 처리는 일단 제외했습니다.

![단어 위치를 0부터 센 결과. 문서, 로그, 관리, 바로 이어짐, 1번, 0, 1, 예, 2번, 2, 0, 아니요, 3번, 0, 2, 아니요.](/img/development-notes/search-postings.svg)

*문서 번호의 교집합에는 세 개가 다 들어옵니다. 위치 차이가 1인 문서만 남기면 한 개입니다.*

## 후보를 찾은 뒤 순서 검사하기

같은 단어가 한 문서에 여러 번 나올 수 있으므로 위치 하나만 기록하지 않고 집합에 모았습니다.

```python
from collections import defaultdict

docs = ["로그 관리 입문", "관리 화면에서 로그 읽기", "로그 수집과 관리"]
index = defaultdict(lambda: defaultdict(set))
for n, doc in enumerate(docs, 1):
    for pos, word in enumerate(doc.split()):
        index[word][n].add(pos)

a, b = index["로그"], index["관리"]
both = a.keys() & b.keys()
phrase = [n for n in both if any(
    pos + 1 in b[n] for pos in a[n])]
print(sorted(both), sorted(phrase))
```

```text
[1, 2, 3] [1]
```

먼저 두 단어가 모두 나온 문서만 고른 뒤 그 안에서 위치를 대조했습니다. 위치를 생략한 색인이라면 원문을 다시 읽어 확인할 수도 있습니다. 문서가 많아질수록 어느 쪽 비용을 감수할 것인지 선택해야 합니다.

## 실제 한국어 검색에서 달라지는 점

‘로그를 관리하는 법’은 이 예제에서 첫 단계조차 통과하지 못합니다. 공백으로 나누면 ‘로그를’과 ‘관리하는’이기 때문입니다. 역색인의 크기나 조회 속도부터 조정해도 이 누락은 해결되지 않습니다.

검색 품질을 검토할 때는 원문과 질의를 각각 분석한 단어 목록, 후보 문서 번호, 최종 순서를 따로 남기겠습니다. 도움말 검색에서는 정확한 구문을 먼저 올리되 관련 문서도 아래에 보여 주는 두 단계 구성을 선택했습니다.

[예제 코드 다운로드](/p/search-postings/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
