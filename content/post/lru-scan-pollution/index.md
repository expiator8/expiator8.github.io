---
slug: lru-scan-pollution
title: "야간 배치가 끝난 뒤 인기 상품 조회가 느려진 이유"
date: 2026-04-23
description: "최근 사용 순으로 세 칸을 관리하는 캐시에 일회성 조회를 섞고 인기 키가 사라지는 순서를 따라갔습니다."
categories: [Software]
tags: [개발 노트]
---

상품 상세 API에는 매일 같은 세 상품을 반복해서 보는 사용자가 있습니다. 새벽에는 정산 작업이 전체 상품을 한 번씩 읽습니다. 캐시의 크기를 줄인 적도 없는데 배치 직후 첫 조회가 모두 원본 DB까지 갈 수 있을까요?

## 세 칸의 캐시를 손으로 채웠다

최근에 사용한 항목을 맨 뒤에 두고 공간이 모자라면 맨 앞을 버리는 LRU를 골랐습니다. A, B, C를 두 번 읽은 다음 처음 보는 X, Y, Z를 한 번씩 읽고 다시 A, B, C를 요청했습니다. 모든 항목의 크기는 같다고 가정했습니다.

![가장 오래된 키부터 왼쪽에 배치. 마지막 요청, 첫 칸, 둘째 칸, 셋째 칸, C, A, B, C, X, B, C, X, Y, C, X, Y, Z, X, Y, Z.](/img/development-notes/lru-scan-pollution.svg)

*배치가 끝날 무렵에는 다시 읽을 가능성이 낮은 세 키만 남아 있습니다.*

## 캐시에 넣지 않는 선택

표준 라이브러리의 OrderedDict로 순서를 드러냈습니다. 두 번째 실행에서는 배치가 원본을 읽되 그 결과를 캐시에 넣지 않습니다. 마지막 세 번의 요청만 따로 세어 봤습니다.

```python
from collections import OrderedDict

def run(bypass):
    cache = OrderedDict()
    hits = []
    for k in "ABCABCXYZABC":
        hits.append(k in cache)
        if bypass and k in "XYZ":
            continue
        cache[k] = 1
        cache.move_to_end(k)
        if len(cache) > 3:
            cache.popitem(last=False)
    return sum(hits[-3:]), len(hits) - sum(hits)

print(run(False), run(True))
```

```text
(0, 9) (3, 6)
```

첫 수는 마지막 세 건 중 적중한 횟수, 둘째 수는 전체 구간의 원본 조회 횟수입니다. 우회하면 배치의 원본 읽기 세 번은 그대로지만 직후의 조회 세 번을 아낍니다. 전체 하루의 평균 적중률만 집계했다면 이 짧은 구간을 놓쳤을 겁니다.

## 어떤 요청에 우회 권한을 줄까

정산용 전체 스캔처럼 다시 읽지 않을 작업은 요청 경로에서 구분할 수 있습니다. 반대로 다음 날 판매할 상품을 미리 읽는 작업이라면 우회가 손해입니다. 일괄 작업이라는 이름보다 직후 같은 키를 다시 읽는 비율을 확인하겠습니다.

이 예제는 순수한 LRU 모형입니다. 실제 Redis와 비교하려면 메모리 제한, 항목 크기와 만료 정책을 맞추고 배치 직전과 직후의 원본 조회량을 함께 재야 합니다.

[예제 코드 다운로드](/p/lru-scan-pollution/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
