---
slug: library-return-outbox
title: "도서 반납은 됐는데 예약자 알림이 사라진 틈"
date: 2026-11-16
description: "SQLite에서 반납 직후 오류를 일으키고 상태 변경과 발송할 일을 한 트랜잭션으로 묶어 복구 경로를 확인했습니다."
categories: [Software]
tags: [개발 노트]
---

도서관 키오스크에는 반납 완료가 떴습니다. 다음 예약자는 책이 준비됐다는 알림을 받지 못했습니다. 반납 처리와 메시지 발행이 서로 다른 시스템에 있기 때문에 생길 수 있는 문제입니다. 이 둘 사이에서 프로세스가 멈추면 무엇이 남는지 작은 DB로 확인했습니다.

## 성공 응답을 줄 수 있는 조건

반납된 책은 다시 대출할 수 있어야 하고, 다음 예약자가 있으면 알림을 보낼 일이 사라지지 않아야 합니다. 알림을 휴대폰이 실제로 받을 때까지 키오스크가 기다릴 필요는 없다고 정했습니다. 이 조건을 만족하는 최소 기록은 책 상태와 미처리 작업입니다.

![발송보다 먼저 보관할 두 가지. 반납 요청, 대출 번호 L7 확인, 한 트랜잭션, 반납 처리와 알림 작업 저장, 커밋, 키오스크에 반납 완료 응답, 별도 작업자, 남은 작업을 읽고 전송.](/img/development-notes/library-return-outbox.svg)

*DB에 발송할 일을 함께 기록하는 방식을 트랜잭셔널 아웃박스라고 합니다.*

## 같은 지점에서 예외를 일으켰다

첫 실행은 책 상태를 먼저 커밋하고 메시지를 보내기 직전에 실패하게 했습니다. 두 번째 실행은 같은 예외 전에 아직 트랜잭션을 끝내지 않습니다. 세 번째는 두 변경을 모두 커밋합니다.

```python
import sqlite3

def run(split, fail):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE loan(id TEXT, returned INT);
        INSERT INTO loan VALUES('L7', 0);
        CREATE TABLE outbox(id TEXT PRIMARY KEY);
    """)
    try:
        with db:
            db.execute("UPDATE loan SET returned=1")
            if split:
                db.commit()
            if fail:
                raise RuntimeError("interrupted")
            db.execute("INSERT INTO outbox VALUES('L7')")
    except RuntimeError:
        pass
    row = db.execute("SELECT returned, (SELECT count(*) FROM outbox) FROM loan").fetchone()
    db.close()
    return row

for args in [(True, True), (False, True), (False, False)]:
    print(run(*args))
```

```text
(1, 0)
(0, 0)
(1, 1)
```

출력은 반납 여부와 남은 작업 수입니다. 첫 줄은 반납됐지만 재시도할 근거가 없습니다. 둘째에서는 반납도 취소돼 다시 시도할 수 있습니다. 셋째에서는 작업자가 나중에 깨어나더라도 알림을 보낼 근거가 한 건 남습니다.

## 복구가 끝나지 않은 지점

실험은 한 행만 있는 메모리 DB에서 예외에 따른 롤백을 확인합니다. 전원 장애나 메시지 브로커까지 시험한 것은 아닙니다. 여러 대출을 다룰 때에는 해당 대출 번호와 미반납 상태를 갱신 조건에 넣고 실제로 한 행을 바꿨을 때만 작업을 만듭니다.

메시지를 보낸 뒤 완료 표시를 쓰기 전에 멈추면 같은 메시지가 두 번 전달될 수도 있습니다. 이 구간은 [수신자와 채널별 전달 키](/p/notification-delivery-key/)로 다룹니다. 운영할 때는 작업 수와 함께 가장 오래 남아 있는 작업의 대기 시간을 확인하겠습니다.

[예제 코드 다운로드](/p/library-return-outbox/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
