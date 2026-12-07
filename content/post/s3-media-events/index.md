---
slug: s3-media-events
title: "S3에 올린 영상은 언제 재생할 수 있을까"
date: 2026-09-30
description: "브라우저 업로드, 변환 작업 접수, 재생 파일 생성을 각각 어떤 신호로 확인할지 정리합니다."
categories: [Software]
tags: [AWS]
---

강의 영상을 올린 직후에는 원본이 저장돼 있어도 저해상도 재생 파일은 아직 없을 수 있습니다. 업로드 요청 하나로 시작하지만, 화면에 ‘재생 가능’이라고 표시할 근거는 그보다 뒤에 생깁니다. 그래서 업로드, 변환 작업 접수, 재생 파일 생성을 각각 다른 신호로 확인합니다.

## 브라우저가 올릴 수 있는 조건

브라우저가 S3에 원본을 직접 올리려면 서명된 URL과 CORS 규칙이 모두 맞아야 합니다. 서버가 특정 객체에 대해 유효 시간이 짧은 서명된 PUT URL(presigned URL)을 발급하면 브라우저는 그 URL로 원본을 보낼 수 있습니다. 이때 URL에 서명한 역할에는 해당 객체에 대한 쓰기 권한이 있어야 합니다. 버킷에는 다른 출처(origin)의 요청을 허용할지 정하는 CORS 규칙도 필요하고, 이 규칙이 브라우저가 보내는 출처, 메서드, 요청 헤더와 맞아야 합니다. 서명과 CORS는 서로를 대신하지 못하므로 각각 확인합니다. 예를 들어 버킷을 공개로 바꿔도, 허용되지 않은 출처에서 보낸 사전 요청(preflight)은 해결되지 않습니다. [S3 CORS 구성 요소](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ManageCorsUsing.html)

## 같은 업로드를 두 번 통보받아도 한 번 처리하기

S3 이벤트와 SQS 메시지는 모두 중복으로 올 수 있으므로, 같은 원본에는 변환 작업이 하나만 등록되게 만듭니다. S3의 객체 생성 이벤트는 한 번 이상 전달될 수 있고, 도착 순서도 보장되지 않습니다. 입력과 출력에 서로 다른 접두사(prefix)를 쓰고 입력 쪽에만 알림을 설정하면, 변환 결과가 다시 변환을 일으키는 순환을 끊을 수 있습니다. S3 버전 관리를 쓴다면 객체 키와 버전 ID를 함께 기록해, 같은 이름으로 다시 올린 원본도 구별합니다. [S3 이벤트의 대상과 전달 순서](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-how-to-event-types-and-destinations.html)

SQS의 가시성 제한 시간(visibility timeout) 동안에는 수신한 메시지가 보통 다른 소비자에게 보이지 않습니다. 하지만 표준 큐에서는 이 시간 안에도 드물게 중복 전달될 수 있습니다. 작업을 끝내기 전에 제한 시간이 지나거나, 성공을 기록한 직후 프로세스가 종료돼도 같은 메시지를 다시 받을 수 있습니다. 그래서 원본 버전마다 작업을 하나만 등록하고, 같은 버전의 요청이 다시 오면 기존 작업에 연결합니다. 메시지는 접수 결과를 저장한 뒤에 삭제합니다. 그래야 다음 단계에서 작업을 이어 갈 수 있습니다. [SQS 메시지 가시성 제한 시간](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

## 재생 버튼을 켜는 기준

재생 버튼은 변환 접수가 아니라 현재 원본 버전의 변환 완료 이벤트를 받았을 때 엽니다.

![AWS의 주문형 영상 변환 구성도. 입력 S3에서 변환 작업을 접수하고, MediaConvert가 결과를 대상 S3에 기록한다. 작업 상태 이벤트는 EventBridge를 거쳐 완료 처리 함수로 간다.](/img/development-notes/aws-vod-foundation-events.png)

*위쪽의 1→3→8은 원본을 읽어 결과 파일을 만드는 경로입니다. 아래쪽의 5→6은 작업 상태를 받아 후속 처리를 시작하는 경로입니다. 변환을 접수한 함수(2)가 성공한 시점에는 출력 버킷(8)에 무엇이 생겼는지 아직 알 수 없습니다. [AWS의 원본 구성도](https://github.com/aws-solutions-library-samples/video-on-demand-on-aws-foundation/blob/8c3b59bb0a13310590c3e01a92307eb8af7ab94f/architecture.png) · [Apache 2.0과 저작권 고지](/img/development-notes/aws-reference-architectures-Apache-2.0.txt)*

MediaConvert(AWS의 영상 변환 서비스)에 변환 요청을 보내면 작업 ID를 받습니다. 이 ID를 저장하고, 접수 직후에는 화면에 ‘처리 중’을 표시합니다. EventBridge로 `COMPLETE` 이벤트를 받으면 그 작업이 현재 입력 버전의 작업인지 대조합니다. 일치하면 결과 경로를 저장하고 재생 버튼을 엽니다. `ERROR`를 받으면 실패한 작업 ID와 오류 코드를 남깁니다. 그러면 사용자가 영상을 교체한 뒤 예전 작업의 완료 알림이 늦게 도착해도 현재 버전의 결과를 덮어쓰지 않습니다. [MediaConvert 작업 상태 이벤트](https://docs.aws.amazon.com/mediaconvert/latest/ug/mediaconvert_event_list.html)

정리하면, 업로드 성공은 원본이 저장됐다는 뜻일 뿐입니다. 재생할 수 있는지는 현재 원본 버전의 변환 완료 이벤트로 판단합니다.
