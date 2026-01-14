---
slug: one-exception-one-trace
title: "예외 하나가 오류 로그 세 줄이 된 이유"
date: 2026-01-14
description: "저장소에서 발생한 실패가 세 계층으로 전파될 때 스택을 남길 위치와 재시도 기록을 구분했습니다."
categories: [Software]
tags: [개발 노트]
---

대시보드에 오류가 세 건 떴습니다. 세 사람이 같은 버튼을 눌렀을까요, 한 요청이 세 번 실패했을까요? 예외가 지나가는 곳마다 기록을 남기면 요청이 딱 한 번 실패한 경우에도 같은 숫자가 나옵니다.

## 각 계층에서 읽을 수 있는 정보

주문 내역을 내려받는 기능을 가정했습니다. 저장소는 어떤 파일을 읽다가 멈췄는지 압니다. 서비스는 그 작업이 월별 내역 생성의 일부라는 것을 압니다. HTTP 처리기는 사용자에게 어떤 결과를 돌려줬는지 압니다. 세 계층 모두 자기 정보를 추가할 이유가 있습니다.

![한 실패가 호출자를 거슬러 올라가는 과정. 저장소, 읽기 시간 초과, 내역 생성, 작업 맥락 추가, HTTP 처리기, 최종 결과 기록.](/img/development-notes/one-exception-one-trace.svg)

*원인과 작업 이름을 위로 전달하면 마지막 처리기에서 한 번에 기록할 수 있습니다.*

## 기록 위치를 한 군데씩 지웠다

세 계층을 재귀 호출로 줄여 봤습니다. 가장 안쪽에서 시간 초과를 한 번 일으킵니다. 예외를 잡았다가 다시 던지는 동작을 고정하고 기록 조건만 바꿉니다.

```python
def run(everywhere):
    records = []

    def call(depth):
        try:
            if depth == 0:
                raise TimeoutError("read")
            call(depth - 1)
        except TimeoutError:
            if everywhere or depth == 2:
                records.append(depth)
            raise

    try:
        call(2)
    except TimeoutError:
        return records

print(run(True), run(False))
assert run(False) == [2]
```

```text
[0, 1, 2] [2]
```

두 경우 모두 호출자는 같은 실패를 받았습니다. 기록을 바깥으로 모으면서 원인까지 사라지지 않도록 예외를 변환할 때 원래 예외를 연결해야 합니다. 자바라면 업무 예외 생성자에 cause를 전달하는 식입니다. 컴파일러가 처리를 강제하는 checked 예외인지 여부만으로 로그 위치를 정할 수는 없었습니다.

## 중간 계층이 실패를 삼킬 때

파일 읽기를 한 번 더 시도해 성공하면 최종 처리기에는 예외가 도착하지 않습니다. 그때는 재시도를 결정한 계층이 시도 횟수와 소요 시간을 남겨야 합니다. 그렇지 않으면 성공률이 그대로인데 응답이 느려진 원인을 놓칩니다.

그래서 운영 화면에서도 ‘최종 실패한 요청 수’와 ‘재시도가 필요했던 요청 수’를 분리하기로 했습니다. 첫 수치는 사용자가 겪은 문제를, 두 번째 수치는 아직 사용자에게 드러나지 않은 지연을 조사할 출발점이 됩니다.

[예제 코드 다운로드](/p/one-exception-one-trace/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
