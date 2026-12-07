---
slug: node-requests-and-queues
title: "Node.js 요청이 느릴 때 어느 대기열을 볼까?"
date: 2026-02-02
description: "이벤트 루프, 로그, 메시지 브로커의 대기 시간을 분리해 병목의 위치를 찾습니다."
categories: [Software]
tags: [개발 노트]
---

보고서 생성 버튼을 누른 사용자가 “거의 1초나 걸린다”고 합니다. 그런데 웹 서버의 평균 응답 시간은 20ms입니다. 두 관측은 동시에 맞을 수 있습니다. 웹 서버가 일감을 접수한 시각과 사용자가 완성된 보고서를 받을 수 있는 시각이 다르기 때문입니다.

## 하나의 보고서에 네 개의 시각 남기기

어느 구간이 느린지 알려면 같은 작업에 시각을 네 개 남기고 구간별로 나눠 봅니다. 아래 표는 실제 측정치가 아니라 계산을 위한 예시입니다. 웹 요청에는 요청 ID를, 큐와 워커에는 같은 작업 ID를 남겼다고 합시다. 서로 다른 서버에서 기록한 시각끼리 뺄 때는 서버들의 시계가 맞는지도 확인해야 합니다.

| 같은 작업의 기록 | 요청을 받은 뒤 경과한 시간 |
| --- | --- |
| 웹 서버가 요청을 받음 | 0ms |
| 큐 접수를 확인하고 HTTP 202 응답 | 20ms |
| 워커가 작업 실행을 시작 | 820ms |
| 결과 파일 저장 완료 | 900ms |

이 요청에서 웹 처리 구간은 20ms, 큐에 접수된 뒤 실행이 시작되기까지는 800ms, 워커가 결과를 만드는 데는 80ms가 걸렸습니다. 사용자가 보는 900ms에서 가장 큰 구간은 큐 대기입니다. 결과가 저장된 뒤 화면을 폴링(일정 간격으로 결과를 다시 묻는 방식)으로 갱신한다면, 사용자가 기다리는 시간에는 폴링 간격도 더해질 수 있습니다.

![900ms 중 접수 20ms, 대기 800ms, 워커 처리 80ms를 같은 축에 놓은 예시](/img/development-notes/queue-time.webp)

*가장 긴 파란 구간 동안 워커는 아직 이 보고서의 계산을 시작하지 않았습니다.*

## 큐가 밀렸다는 것과 이벤트 루프가 막혔다는 것

대기가 길다면 큐에 작업이 밀린 것인지, Node 프로세스의 이벤트 루프가 막힌 것인지 나눠서 확인합니다. 큐 쪽에서는 먼저 요청이 뜸한 동안에도 대기열이 줄어드는지, 워커가 해당 큐를 구독하고 있는지 봅니다. 일부 작업만 오래 걸린다면 작업별 실행 시간의 분포와 입력 크기를 대조합니다. 외부 파일 서버의 응답을 기다리는 워커와 CPU로 보고서를 압축하는 워커는 둘 다 ‘실행 중’이지만 늘려야 할 자원이 다릅니다. Celery 워커에서 같은 작업 ID로 큐와 워커의 기록을 따라가는 사례는 [웹 요청은 끝났는데 백그라운드 작업이 멈춰 있을 때](/p/finding-where-a-worker-stalls/)에 있습니다.

이벤트 루프는 Node가 대기 중인 콜백을 하나씩 꺼내 실행하는 반복 구조입니다. Node 프로세스에서는 `monitorEventLoopDelay()`로 이 루프가 제때 돌아오지 못한 시간을 관측할 수 있습니다. 아래 코드는 조사할 프로세스에 측정기를 하나만 설치하고, 일정 기간마다 그 기간의 지연을 읽는 예입니다. 출력값의 단위가 나노초이므로 밀리초로 바꿉니다.

```js
import { monitorEventLoopDelay } from "node:perf_hooks";

const delay = monitorEventLoopDelay({ resolution: 20 });
delay.enable();
const interval = setInterval(() => {
  console.log({ loopDelayP99Ms: delay.percentile(99) / 1e6 });
  delay.reset();
}, 10_000);
interval.unref();
```

이 값은 특정 보고서 한 건이 CPU를 쓴 시간이 아닙니다. 같은 시간대에 대용량 동기 계산, 로그 직렬화, 가비지 컬렉션 가운데 무엇이 있었는지 좁히는 단서입니다. 로그도 원인이 될 수 있습니다. 요청 본문을 통째로 로그에 남기면 관측하려고 넣은 기록이 오히려 처리 시간을 늘릴 수 있습니다. [Node.js 이벤트 루프 지연 측정](https://nodejs.org/api/perf_hooks.html) · [이벤트 루프와 워커 풀](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop)

![Node.js의 monitorEventLoopDelay 실측. 10ms 간격으로 관측했을 때 유휴 구간의 최댓값은 11.1ms, 동기 계산 100ms를 넣은 구간에서는 108.1ms였다.](/img/development-notes/node-event-loop-delay.png)

*위 코드 조각과는 설정이 다른 별도 실험으로, Node.js 24.14.0에서 직접 실행했습니다. 이 실험에서는 10ms 간격으로 이벤트 루프를 관측하고, 유휴 구간과 100ms짜리 동기 계산을 넣은 구간의 최댓값을 따로 읽었습니다. 그림의 숫자는 이 프로세스에서 타이머가 늦어진 흔적입니다. 앞 예시의 800ms처럼 워커가 작업을 집어 가기까지 걸린 시간은 이 값이 아니라 작업에 남긴 시각에서 따로 구합니다. [Node.js의 이벤트 루프 지연 히스토그램](https://nodejs.org/api/perf_hooks.html#perf_hooksmonitoreventloopdelayoptions)*

## 숫자가 줄었을 때 다시 세어야 할 것

워커 수를 바꿔 대기 시간이 줄었다면, 그사이 작업이 빠지거나 두 번 처리되지 않았는지도 세어 봅니다. 예를 들어 보고서 100건을 넣고 워커 수를 바꿨다면, 대기 시간뿐 아니라 고유한 작업 기준으로 접수·시작·완료 건수를 대조합니다. 워커가 결과를 저장한 직후 종료돼 같은 메시지를 다시 받는 경우도 포함해 셉니다. 대기열은 빨리 줄었는데 결과가 누락되거나 알림이 두 번 갔다면, 원래 풀려던 문제를 해결한 것이 아닙니다. 브로커를 바꾸거나 워커를 늘리는 결정은, 이 관측에서 실제로 밀린 구간과 필요한 재전송 보장 수준을 확인한 뒤에 내릴 수 있습니다.

정리하면, 느리다는 신고를 받았을 때는 같은 작업의 시각을 구간별로 나눠 가장 긴 구간이 큐 대기인지, 이벤트 루프 지연인지, 실행 시간인지부터 확인합니다.

## 함께 읽은 글

- **요청과 실행 관측**  [HTTP 요청이 지나는 경로 · 미리보기](https://codebyumar.medium.com/only-1-of-developers-truly-understand-what-happens-behind-every-http-request-e7270549b83b) · [이벤트 루프 지연과 역압](https://medium.com/@Nexumo_/7-node-js-event-loop-tuning-secrets-for-web-scale-backends-f64cf04c9599) · [NestJS 트레이스와 로그 연결](https://medium.com/@connect.hashblock/nestjs-opentelemetry-observability-from-day-one-5d307f4d46f2)
- **기록 비용과 메모리 수명**  [API 호출 로깅의 비용](https://article.arunangshudas.com/how-to-log-every-api-call-without-slowing-down-your-server-8d3437bf7a33) · [타이머와 남은 참조](https://medium.com/@connect.hashblock/10-common-mistakes-that-cause-memory-leaks-in-node-js-51e5b917c2ce)
- **브로커 선택**  [Kafka·RabbitMQ·SQS 선택 경험 · 미리보기](https://medium.com/@speedcraft21/kafka-vs-rabbitmq-vs-aws-sqs-i-lost-30k-choosing-wrong-3c5d9980efc9)
- **삭제 표시가 남은 주소**  [저장된 Node.js 최적화 글 주소 · 삭제 표시](https://medium.com/@diyasanjaysatpute147/10-node-js-tricks-that-made-my-apps-30x-faster-3a69b3318867)
