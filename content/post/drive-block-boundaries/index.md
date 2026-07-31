---
slug: drive-block-boundaries
title: "파일 맨 앞에 한 글자를 넣었는데 왜 전부 다시 올릴까?"
date: 2026-07-31
description: "고정 길이로 자른 블록과 내용에 따라 자른 블록의 재사용 가능량을 비교했습니다."
categories: [Software]
tags: [개발 노트]
---

파일 동기화 서비스를 설계하면서 ‘바뀐 블록만 다시 올린다’고 적었습니다. 마지막 글자를 고칠 때는 자연스러운 설명이었는데 첫 줄에 한 글자를 추가하자 바로 문제가 생겼습니다. 내용 대부분이 같은데 블록의 시작점이 전부 달라졌습니다.

## 긴 문서를 열두 바이트로 줄였다

원본은 `abc|def|ghi|`입니다. 여기에 X 한 글자를 앞에 넣었습니다. 첫 방법은 앞에서 네 바이트씩 끊습니다. 두 번째 방법은 구분자까지 한 덩어리로 봅니다. 원본에서는 두 방법의 경계가 정확히 같습니다.

![앞에 X를 삽입한 뒤 블록 비교. 방식, 첫 블록, 두 번째, 세 번째, 원본, abc¦, def¦, ghi¦, 고정 길이, Xabc, ¦def, ¦ghi, 구분자, Xabc¦, def¦, ghi¦.](/img/development-notes/drive-block-boundaries.svg)

*그림에서 ¦는 코드의 세로줄 문자입니다. 고정 길이 방식에는 맨 끝에 한 바이트가 더 남습니다.*

## 원본에서 다시 쓸 수 있는 바이트 수

블록 해시 대신 짧은 바이트열 자체를 비교했습니다. 기존에 없는 블록의 길이만 합하면 다시 보내야 할 본문 크기를 구할 수 있습니다.

```python
old = b"abc|def|ghi|"
new = b"X" + old

def fixed(b):
    return [b[i:i+4] for i in range(0, len(b), 4)]

def records(b):
    parts = b.split(b"|")
    blocks = [p + b"|" for p in parts[:-1]]
    if parts[-1]:
        blocks.append(parts[-1])
    return blocks

for split in (fixed, records):
    known = set(split(old))
    print(sum(len(p) for p in split(new) if p not in known))
```

```text
13
5
```

고정 길이는 13바이트, 구분자 기준은 5바이트를 다시 보냅니다. 두 번째 결과에서는 뒤쪽 두 블록을 그대로 활용했습니다. 블록 목록과 해시를 주고받는 비용은 빼고 계산했습니다.

## 임의의 바이너리 파일이라면

실제 파일에는 적당한 간격으로 구분자가 나타난다는 보장이 없습니다. 내용 기반 청킹은 이동하는 구간의 해시 등을 이용해 경계 후보를 찾습니다. 너무 크거나 작은 조각이 계속 생기지 않게 크기 제한도 필요합니다. 위 코드는 경계가 다시 맞아지는 원리만 분리한 예제입니다.

마지막으로 두 기기가 같은 버전에서 출발해 따로 편집하는 경우에는 블록 재사용률이 아무리 높아도 누가 쓴 내용을 살릴지는 결정할 수 없습니다. 새 블록을 먼저 올리고 파일 목록을 교체할 때 원본 버전을 검사해 충돌한 두 사본을 보존하겠습니다.

[예제 코드 다운로드](/p/drive-block-boundaries/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
