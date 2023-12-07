---
slug: node-requests-and-queues
title: "Node.js 요청이 느릴 때 어느 대기열을 볼까?"
date: 2026-02-02
description: "이벤트 루프, 로그, 메시지 브로커의 대기 시간을 분리해 병목의 위치를 찾습니다."
categories: [Software]
tags: [개발 노트]
---

사진 목록을 요청했는데 브라우저가 오래 기다립니다. 서버에서 CPU가 바빴을 수도 있고, 애플리케이션에 도착하기 전에 기다렸을 수도 있습니다. HTTP 요청 경로를 다룬 글과 OpenTelemetry 글을 연결하면, 브라우저에서 본 시간과 서버 내부의 한 구간을 같은 값으로 착각하지 않을 수 있습니다. 요청 식별자를 남기고 같은 시각의 트레이스·로그를 대조합니다. [HTTP 요청이 지나는 경로 · 미리보기](https://codebyumar.medium.com/only-1-of-developers-truly-understand-what-happens-behind-every-http-request-e7270549b83b) · [NestJS 트레이스와 로그 연결](https://medium.com/@connect.hashblock/nestjs-opentelemetry-observability-from-day-one-5d307f4d46f2)

## 이벤트 루프의 지연과 메모리 증가

외부 응답을 기다리는 요청이 많다고 이벤트 루프가 반드시 막히는 것은 아닙니다. 이벤트 루프 튜닝 글은 사용률과 지연을 측정한 뒤 CPU 작업을 분리하고, 스트림에서 생산 속도를 조절하는 순서로 접근합니다. 느린 소비자에게 데이터를 계속 쌓아 주면 처리량이 조금 올라가는 동안 메모리는 더 빠르게 불어날 수 있습니다. [이벤트 루프 지연과 역압](https://medium.com/@Nexumo_/7-node-js-event-loop-tuning-secrets-for-web-scale-backends-f64cf04c9599)

노드가 며칠 후에만 느려진다면 요청이 끝나도 남아 있는 객체를 살펴봅니다. 메모리 누수 글의 타이머처럼 콜백이 참조를 붙들면 수명이 끝난 작업도 수집되지 않을 수 있습니다. 요청마다 상세 로그를 동기적으로 만드는 비용도 따로 측정합니다. 본문 전체를 복사하는 대신 진단에 쓸 경로, 응답 코드, 시간, 요청 식별자 정도로 시작하면 비용과 노출 범위를 줄일 수 있습니다. [타이머와 남은 참조](https://medium.com/@connect.hashblock/10-common-mistakes-that-cause-memory-leaks-in-node-js-51e5b917c2ce) · [API 호출 로깅의 비용](https://article.arunangshudas.com/how-to-log-every-api-call-without-slowing-down-your-server-8d3437bf7a33)

## HTTP 응답 이후의 지연

요청을 큐에 넣고 접수 번호를 돌려준다면 애플리케이션의 응답 시간과 실제 작업 완료까지의 시간이 갈라집니다. 브로커를 비교할 때에는 소비가 느려졌을 때 쌓이는 양, 이전 메시지를 다시 읽어야 하는지, 실패 후 중복 처리 비용을 먼저 적습니다. 한 서비스의 청구 금액이 다른 트래픽 패턴에서도 그대로 반복된다고 가정하면 판단을 그르칠 수 있습니다. [Kafka·RabbitMQ·SQS 선택 경험 · 미리보기](https://medium.com/@speedcraft21/kafka-vs-rabbitmq-vs-aws-sqs-i-lost-30k-choosing-wrong-3c5d9980efc9)

Node.js 최적화에 관한 아래 저장 주소에는 저자 삭제 표시가 남아 있습니다. 해당 글의 성능 수치는 비교에서 제외했습니다. [저장된 Node.js 최적화 글 주소 · 삭제 표시](https://medium.com/@diyasanjaysatpute147/10-node-js-tricks-that-made-my-apps-30x-faster-3a69b3318867)
