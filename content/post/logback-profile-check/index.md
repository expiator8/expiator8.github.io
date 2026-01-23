---
slug: logback-profile-check
title: "로컬에서는 보이던 로그가 운영 파일에서 사라진다면"
date: 2026-01-23
description: "로거 수준과 출력 대상의 필터를 따로 바꾸며 어느 단계에서 이벤트가 걸러지는지 추적했습니다."
categories: [Software]
tags: [개발 노트]
---

개발 중에는 주문의 상태 변화를 자세히 보고 싶고, 운영 중에는 완료와 실패만 파일로 모으고 싶습니다. 이 요구를 적고 보니 ‘운영에서는 INFO’라는 한 줄에 두 가지 결정이 섞여 있었습니다. 어떤 이벤트를 만들지, 만들어진 이벤트를 어디로 보낼지 따로 정해야 합니다.

## 출력 경로를 먼저 그렸다

애플리케이션에서는 SLF4J로 기록을 요청하고 Logback 설정에서 출력 대상을 연결하는 구성을 잡았습니다. 이때 실제 콘솔이나 파일로 내보내는 구성 요소가 appender입니다. 실험에서는 로거의 유효 레벨과 appender의 하한 필터 두 단계만 남겼습니다.

![같은 이벤트를 세 환경으로 보내기. 환경, 로거, 출력 하한, 남은 건수, 개발, DEBUG, DEBUG, 4건, 운영, INFO, WARN, 2건, 점검, DEBUG, WARN, 2건.](/img/development-notes/logback-profile-check.svg)

*점검 환경에서 로거만 DEBUG로 내려도 파일에 기록되는 줄 수는 늘지 않습니다.*

## 한 단계만 바꿔 보는 설정 검사

입력은 DEBUG, INFO, WARN, ERROR 한 건씩입니다. 아래 코드는 순서를 숫자로 바꿔 두 관문을 통과한 항목을 셉니다. JVM을 실행하지 않고 설정 의도를 확인하기 위한 모형입니다.

```python
levels = ["DEBUG", "INFO",
          "WARN", "ERROR"]

def emitted(logger, sink):
    a = levels.index(logger)
    b = levels.index(sink)
    floor = max(a, b)
    return levels[floor:]

for pair in [("DEBUG", "DEBUG"),
             ("INFO", "WARN"),
             ("DEBUG", "WARN")]:
    print(*emitted(*pair))
kept = emitted("INFO", "DEBUG")
assert kept == levels[1:]
```

```text
DEBUG INFO WARN ERROR
WARN ERROR
WARN ERROR
```

반대로 출력 필터만 DEBUG로 내리고 로거를 INFO에 두면 이미 버려진 DEBUG를 복구할 수 없습니다. 이 경우에는 파일 경로를 바꾸거나 수집기를 재시작해도 효과가 없습니다.

## 환경이 바뀌어도 유지할 약속

Spring 프로필별로 `application-dev.properties`와 `application-prod.properties`에서 `logging.config`가 가리키는 파일을 나누는 방식을 택했습니다. 파일이 두 벌이면 운영 설정에만 필드가 빠질 수 있어 요청 번호와 이벤트 이름은 두 환경에서 같은 이름을 쓰기로 했습니다.

실제 배포 전에는 프로필마다 같은 요청을 한 번 보내고, 콘솔과 파일을 각각 확인하겠습니다. 하위 로거와 상위 로거에 같은 출력 경로가 연결돼 줄이 중복되는 경우는 이 숫자 모형이 잡지 못합니다. 빠진 줄뿐 아니라 같은 요청 번호가 두 번 나타나는지도 확인해야 하는 이유입니다.

[예제 코드 다운로드](/p/logback-profile-check/demo.py) · Python 3에서 `python3 demo.py`로 실행할 수 있습니다.
