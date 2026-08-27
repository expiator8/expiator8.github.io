---
slug: mutual-match-race
title: "서로 동시에 좋아요를 눌렀는데 매칭이 사라졌다"
date: 2026-08-27
description: "두 사용자가 서로의 반응을 읽고 저장하는 여섯 순서를 나열해 누락과 중복이 생기는 조건을 찾았습니다."
categories: [Software]
tags: [개발 노트]
---

두 사람이 서로에게 좋아요를 누르면 대화방 하나가 열리는 기능을 만들고 싶었습니다. 상대가 이미 눌렀는지 확인하고 내 반응을 저장하면 될 것 같았습니다. 두 사람이 거의 동시에 누를 수 있다는 조건을 추가하자 반례가 나왔습니다.

## 두 방향의 반응과 하나의 관계

A가 B에게 누른 것과 B가 A에게 누른 것은 다른 사실입니다. 반면 A와 B의 매칭은 순서에 관계없이 하나입니다. 처음 구현에서는 각 요청이 상대의 기록을 읽고, 그 결과를 기억한 채 자기 반응을 저장하고 매칭을 결정하도록 했습니다.

![아무도 매칭을 만들지 않는 순서. A가 조회, B의 반응 없음, B가 조회, A의 반응 없음, A가 저장, 앞서 읽은 결과로 종료, B가 저장, 앞서 읽은 결과로 종료.](/img/development-notes/mutual-match-race.svg)

*두 반응이 모두 남았는데 매칭을 만드는 요청은 한 건도 없습니다.*

## 실행 순서를 직접 열거했다

R은 상대 반응 조회, W는 자기 반응 쓰기입니다. 각 사용자의 내부 순서를 유지하는 경우만 골랐습니다. 반응은 한번 저장하면 다른 요청에서 바로 볼 수 있게 했습니다.

```python
from itertools import permutations
from collections import Counter

def outcomes(first):
    counts = Counter()
    for seq in permutations(["AR", "AW", "BR", "BW"]):
        if any(next(x[1] for x in seq if x[0] == u) != first
               for u in "AB"):
            continue
        hits = sum(seq.index(u+"R") > seq.index(v+"W")
                   for u, v in [("A", "B"), ("B", "A")])
        counts[hits] += 1
    return sorted(counts.items())

print(outcomes("R"))
print(outcomes("W"))
```

```text
[(0, 4), (1, 2)]
[(1, 2), (2, 4)]
```

출력의 각 쌍은 매칭 생성 시도 횟수와 그런 순서의 개수입니다. 먼저 읽으면 여섯 경우 중 네 경우가 0회입니다. 먼저 쓰면 누락은 사라지지만 이번에는 네 경우에서 두 번 시도합니다. 이는 가능한 순서의 개수이며 실제 장애 확률을 의미하지 않습니다.

## 같은 두 사람을 한 키로 묶기

두 반응을 저장하고, 매칭은 두 사용자 번호를 정렬한 쌍에 고유 제약을 걸어 한 번만 생성하겠습니다. 대화방 생성 알림도 실제로 새 행을 만든 쪽에서만 시작해야 합니다.

읽기 복제본이 늦게 따라오면 먼저 쓰는 방식에서도 양쪽 모두 상대를 못 볼 수 있습니다. 그 조건에서는 같은 저장소에서 두 반응을 다시 확인하거나, 누락된 관계를 뒤늦게 연결하는 대조 작업이 필요합니다.

[예제 코드 다운로드](/p/mutual-match-race/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
