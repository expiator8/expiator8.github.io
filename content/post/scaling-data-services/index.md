---
slug: scaling-data-services
title: "데이터가 커질 때 무엇부터 나눌까"
date: 2026-08-26
description: "메모리보다 큰 CSV를 집계하는 예로, 데이터를 나눠 처리할 때 늘어나는 비용과 실패 후 다시 시작할 지점을 따져 봅니다."
categories: [Software]
tags: [개발 노트]
---

10GB짜리 계량기 사용량 CSV를, 메모리가 512MiB인 작업에서 집계해야 합니다. 필요한 출력은 날짜별 총사용량(Wh)입니다. 파일 전체를 데이터프레임으로 읽다가 메모리가 부족해 실패했다고 합시다. 서버를 늘리면 당장의 오류는 피할 수 있을지 모릅니다. 하지만 파일을 70%쯤 읽은 뒤 작업이 중단되면, 다시 실행할 때 이미 더한 값을 또 더하는 문제는 그대로 남습니다. **이 작업에는 한 번에 메모리에 올릴 범위와, 실패 뒤 다시 처리할 범위를 둘 다 정해야 합니다.**

## 무엇을 메모리에 유지해야 할까

메모리에 계속 들고 있어야 할 것은 파일 전체가 아니라 날짜별 부분합입니다. 예시 입력의 레코드마다 관측일, 정수 사용량, 비고라는 세 필드가 있습니다. 같은 날짜에 120Wh와 80Wh가 있으면 그날의 결과는 200Wh입니다. 비고에는 쉼표나 줄바꿈이 들어갈 수 있습니다. 그래서 파일의 한 줄이 항상 CSV 레코드 하나와 같지는 않습니다. 줄 단위로 자르지 말고 CSV 파서가 레코드를 구분하게 합니다.

```python
import csv
from collections import Counter
from itertools import islice

with open("readings.csv", encoding="utf-8", newline="") as source:
    readings = csv.DictReader(source)
    while True:
        daily_totals = Counter()
        for reading in islice(readings, 1000):
            daily_totals[reading["day"]] += int(reading["watt_hours"])
        if not daily_totals:
            break
        print(dict(daily_totals))
```

이 코드는 레코드를 1,000개씩 읽어 배치마다 날짜별 부분합을 출력합니다. 예시의 두 건이 같은 배치에 있다면 그 날짜에는 200이 찍힙니다. 실제 작업에서는 이 출력 자리에 다음 절의 DB 트랜잭션을 연결합니다. 그렇다고 어떤 입력이든 512MiB 안에 들어온다는 뜻은 아닙니다. 레코드 하나의 최대 크기와, 한 배치에 나올 수 있는 서로 다른 날짜 수도 제한해야 합니다. 예시 파일처럼 날짜 종류가 적으면 날짜별 부분합만 들고 있으면 됩니다. 하지만 기기 ID마다 따로 집계하도록 요구가 바뀌면, 입력 크기가 같아도 메모리에 쌓이는 상태가 훨씬 커집니다. [Python CSV 모듈의 레코드 처리](https://docs.python.org/3/library/csv.html)

## 3번째 배치에서 정지 버튼을 누르면

중단 뒤 다시 실행해도 같은 배치를 두 번 더하지 않으려면, 배치마다 남기는 완료 표식을 합계와 같은 트랜잭션에 넣습니다. 배치는 파서가 돌려준 **레코드 1,000개**로 묶습니다. 다시 실행할 때도 같은 입력을 읽도록 처리할 파일 버전을 고정하고, 파일 버전과 배치 번호를 합쳐 배치마다 고유 키를 만듭니다. 마지막 배치는 1,000개보다 적어도 그대로 처리합니다. 배치 하나를 DB에 반영하는 트랜잭션은 다음 순서로 동작합니다.

1. 배치의 고유 키로 완료 표식을 삽입합니다. 표식이 이미 있다면 그 배치는 건너뜁니다.
2. 표식을 처음 삽입했다면 날짜별 부분합을 최종 합계에 더합니다.
3. 표식과 합계를 함께 커밋합니다. 중간에 오류가 나면 둘 다 취소합니다.

세 번째 배치를 처리하다 작업이 멈췄다고 합시다. 처음 레코드 2,000개의 합은 이미 커밋된 상태입니다. 세 번째 트랜잭션이 커밋되기 전에 멈췄다면 표식도 합계도 취소됐으므로, 다음 실행에서 세 번째 배치를 다시 더합니다. 커밋 직후에 멈췄다면 표식이 이미 있으므로 다음 실행은 그 배치를 건너뜁니다. 완료 표식은 파일에 먼저 쓰고 합계는 DB에 따로 쓰는 방식으로는 이 두 경우를 구분할 수 없습니다.

다시 실행할 때 CSV를 처음부터 파싱하면서 완료된 배치를 지나가는 방식은 단순하지만, 앞부분을 다시 읽는 시간이 듭니다. 그 시간이 문제라면 원본을 처음부터 따로따로 재개할 수 있는 독립 파일 여러 개로 나눠 저장할 수 있습니다. 반면 파일의 임의 바이트 위치로 건너뛰어 읽기를 재개하는 방식은 위험합니다. 따옴표 안의 줄바꿈을 고려하지 않으면 레코드 중간부터 읽기 시작할 수 있습니다.

![처음 두 배치가 커밋되고 세 번째 처리 중 중단된 뒤의 재시작 위치](/img/development-notes/batch-boundaries.webp)

*결과와 완료 표식이 같은 트랜잭션에 있으면 커밋 직후에 멈춰도 이전 배치의 합계를 다시 더하지 않습니다.*

## 처리량보다 먼저 볼 두 숫자

처리 속도를 높이기 전에 합계가 맞는지 확인하고, 최대 메모리와 커밋당 소요 시간이라는 두 숫자를 봅니다. 먼저 같은 날짜 두 건을 넣은 작은 입력을 여러 번 실행해도 합계가 200Wh로 유지되는지 봅니다. 이어서 같은 날짜의 두 건을 2,000번째와 2,001번째 레코드에 놓아, 두 건이 서로 다른 배치로 나뉘게 해 봅니다. 파일 전체를 돌릴 때는 최대 메모리와 커밋당 소요 시간을 따로 관찰합니다. 배치 크기를 키우면 DB 왕복 횟수는 줄지만, 실패했을 때 다시 처리할 데이터와 트랜잭션 시간은 늘어납니다.

속도를 높일 방법은 병목이 어디에 있느냐에 따라 다릅니다. 배치 하나를 커밋하는 동안 CPU가 놀고 있다면, 그동안 다음 배치를 읽어 대기열 한 칸에 준비해 둘 수 있습니다. 이때는 DB에 쓰는 배치와 새로 읽은 배치가 메모리에 함께 있으므로 최대 메모리 사용량을 다시 잽니다. 반대로 CPU 시간을 대부분 레코드 해석에 쓰고 있다면, DB 쓰기와 겹쳐 실행해도 해석 자체는 빨라지지 않습니다. 독립된 파일들의 부분합은 여러 코어에서 나눠 계산할 수 있습니다. 다만 같은 날짜의 최종 합계에 더할 때는 동시에 더한 값 하나가 사라지는 갱신 유실(lost update)이 없도록 저장해야 합니다.

가령 파서가 초당 세 배치를 만들고 DB는 두 배치만 커밋할 수 있다면, 크기 제한이 없는 대기열에는 1분 뒤 60배치가 쌓입니다. 워커를 늘려도 DB의 처리 한도가 그대로라면 적체는 계속됩니다. 대기열이 차면 파서를 잠시 멈추게 해야(배압, backpressure) 512MiB라는 처음 조건을 지킬 수 있습니다. 처리 속도를 잴 때도 파서가 읽은 건수와 DB에 커밋된 건수를 따로 세어야 이 차이가 드러납니다.

정리하면, 데이터가 커질 때 먼저 나눌 것은 서버가 아니라 작업 단위입니다. 메모리에 둘 상태의 상한을 정하고, 결과와 완료 표식을 함께 커밋하는 배치를 만들고, 읽는 속도와 쓰는 속도의 차이를 확인한 다음에 처리량을 늘립니다.

## 더 읽기

큰 파일을 읽고 재개하는 문제는 [메모리보다 큰 CSV 처리](https://medium.com/@sarveshkhamkar321/i-have-a-10gb-csv-file-and-only-512mb-ram-the-interview-question-that-stumped-me-f5c5c0994d3a), 동시에 여러 일을 진행하는 방식은 [동시성·병렬성·비동기 처리 · 저자 공유 전문](https://code.likeagirl.io/concurrency-parallelism-async-47312e0be553)에서 다룹니다. 저장소를 나누기 전 고려할 선택지에는 [PostgreSQL 벡터 검색 · 공개 부분](https://medium.com/@ArkProtocol1/the-new-postgres-feature-that-just-killed-the-vector-database-hype-cycle-556146ed5961), [UUID 기본키와 저장 비용 · 공개 부분](https://medium.com/@ArkProtocol1/after-3-years-and-200m-rows-i-finally-stopped-using-uuids-as-primary-keys-36f1f48f291b)이 있습니다.

프로세스나 서버를 나눌 때 새로 생기는 비용은 [모놀리스와 서비스 경계 · 공개 부분](https://medium.com/@yashbatra11111/how-netflix-accidentally-proved-monoliths-scale-better-than-microservices-f2d66f0a0bb5), [컨테이너 오케스트레이션 비용 · 공개 부분](https://medium.com/the-tech-notes/kubernetes-is-officially-doomed-and-linus-torvalds-warned-us-6f0532202ee8), [Kubernetes 구축 회고](https://medium.com/@yawgyamfiprempeh27/i-built-a-production-grade-kubernetes-platform-in-48-hours-db5629fba0e3), [대량 알림 전송 설계 · 저자 공유 전문](https://codefarm0.medium.com/system-design-interview-how-would-you-send-1-million-notifications-without-overwhelming-your-5a59b723127d)에서 비교할 수 있습니다.
