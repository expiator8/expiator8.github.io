---
slug: replica-range-repair
title: "복제본에서 한 블록만 달라졌을 때 차이가 난 구간 찾기"
date: 2026-05-29
description: "머클 트리의 상위 해시부터 비교해 한 블록만 바뀐 사본을 찾고 모든 블록이 바뀌는 경우와 비교했습니다."
categories: [Software]
tags: [개발 노트]
---

백업 서버가 잠시 멈췄다가 돌아왔습니다. 복제 작업을 처음부터 다시 하면 단순하지만 큰 파일을 매번 전송해야 합니다. 우선 양쪽 파일 중 다른 부분이 어디인지 좁혀 보기로 했습니다.

## 여덟 블록으로 줄여서 그린 트리

각 블록을 해시한 다음 이웃한 두 해시를 순서대로 붙여 다시 해시합니다. 이 과정을 반복해 맨 위에 값 하나가 남는 구조가 머클 트리입니다. 왼쪽과 오른쪽의 블록 경계와 순서가 같아야 의미 있는 비교가 됩니다.

![0부터 세어 5번 블록만 바꾼 경우. 전체 0~7, 루트가 달라 아래로 이동, 두 묶음 비교, 0~3은 같고 4~7은 다름, 4~7 분할, 4~5만 다르고 6~7은 같음, 마지막 비교, 4는 같고 5가 다름.](/img/development-notes/replica-range-repair.svg)

*같은 해시를 만난 묶음은 그 아래를 방문하지 않습니다.*

## 바뀐 블록 수에 따라 비교 횟수 세기

트리를 미리 만들어 둔 상태에서 양쪽 노드의 해시를 대조한 횟수와 교체할 블록 수를 셌습니다. 데이터는 블록 수가 2의 거듭제곱일 때로 제한했습니다.

```python
from hashlib import sha256

def tree(data):
    if len(data) == 1:
        return (sha256(data).digest(),)
    m = len(data) // 2
    a, b = tree(data[:m]), tree(data[m:])
    return sha256(a[0] + b[0]).digest(), a, b

def compare(a, b):
    if a[0] == b[0]:
        return 1, 0
    if len(a) == 1:
        return 1, 1
    x, y = compare(a[1], b[1])
    u, v = compare(a[2], b[2])
    return 1 + x + u, y + v

for other in [b"abcdefgh", b"abcdeXgh", b"12345678"]:
    print(compare(tree(b"abcdefgh"), tree(other)))
```

```text
(1, 0)
(7, 1)
(15, 8)
```

모두 같으면 한 번, 한 곳이 다르면 일곱 번, 전부 다르면 열다섯 번 비교합니다. 마지막 경우는 여덟 블록을 순서대로 대조하는 편이 더 간단합니다. 블록이 만 개라면 마지막 묶음을 어떻게 채울지와 파일 순서도 먼저 합의해야 합니다.

## 차이가 적을 때의 이득을 계산하기

한 번의 동기화를 위해 양쪽 원본 전체를 읽어 트리를 새로 계산하면 디스크 읽기는 줄지 않습니다. 변경 때마다 해당 경로의 해시를 갱신해 놓고 같은 범위를 여러 번 대조하는 백업에 더 적합합니다. 어느 사본으로 덮을지는 해시가 답해 주지 않으므로 원본의 버전 확인도 필요합니다.

[예제 코드 다운로드](/p/replica-range-repair/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
