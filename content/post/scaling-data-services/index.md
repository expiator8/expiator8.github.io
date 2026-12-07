---
slug: scaling-data-services
title: "데이터가 커질 때 무엇부터 나눌까"
date: 2026-08-26
description: "파일, 서비스, 저장소의 경계를 바꿀 때 늘어나는 비용과 실패 후 재개 조건을 따져봅니다."
categories: [Software]
tags: [개발 노트]
---


처리가 느릴 때 서버를 늘리기 전에 어떤 자원이 먼저 소진되는지 기록합니다. 파일 하나가 메모리보다 큰지, 처리기가 네트워크 응답을 기다리는지, 저장소의 검색이 병목인지에 따라 나눌 대상이 달라집니다.

## 데이터와 처리 단위

한 레코드씩 읽거나 제한된 배치로 묶으면 전체 입력을 메모리에 올릴 필요가 없습니다. 이미 처리한 레코드를 기록하면 오류 뒤에 어디서 이어갈지도 정할 수 있습니다. [메모리보다 큰 CSV 처리](https://medium.com/@sarveshkhamkar321/i-have-a-10gb-csv-file-and-only-512mb-ram-the-interview-question-that-stumped-me-f5c5c0994d3a)

여러 작업을 번갈아 진행하는 것, 실제로 동시에 실행하는 것, 결과를 기다리는 동안 제어를 돌려주는 것은 구분할 수 있습니다. 네트워크 대기와 CPU 계산을 따로 측정해야 할 이유입니다. [동시성·병렬성·비동기 처리 · 공개 부분](https://code.likeagirl.io/concurrency-parallelism-async-47312e0be553)

기존 관계형 DB와 같은 곳에서 임베딩을 검색할 수 있게 하는 pgvector를 전용 저장소와 비교한 글입니다. 자료형과 인덱스가 제공되더라도 필요한 재현율과 응답 시간은 보유한 데이터로 측정해야 합니다. [PostgreSQL 벡터 검색 · 공개 부분](https://medium.com/@ArkProtocol1/the-new-postgres-feature-that-just-killed-the-vector-database-hype-cycle-556146ed5961)

## 서비스를 나눌 때 생기는 작업

프로세스 안의 호출을 네트워크 너머로 옮기면 직렬화, 시간 초과 처리, 서비스 간 추적까지 필요합니다. 실제로 독립 확장이 필요한 기능부터 찾는 편이 판단하기 쉽습니다. [모놀리스와 서비스 경계 · 공개 부분](https://medium.com/@yashbatra11111/how-netflix-accidentally-proved-monoliths-scale-better-than-microservices-f2d66f0a0bb5)

Kubernetes 운영에 드는 구성과 유지보수 비용을 지적하는 의견입니다. 작은 서비스를 올리는 팀이라면 장애 원인을 찾고 설정을 갱신할 사람의 시간도 계산에 넣습니다. [컨테이너 오케스트레이션 비용 · 공개 부분](https://medium.com/the-tech-notes/kubernetes-is-officially-doomed-and-linus-torvalds-warned-us-6f0532202ee8)

다중 노드 클러스터에 GitOps, 비밀 관리, 관측 도구를 붙인 실습 회고입니다. 배포 명령이 성공한 뒤 장애 원인을 추적할 수 있는지도 별도의 결과로 확인합니다. [Kubernetes 구축 회고](https://medium.com/@yawgyamfiprempeh27/i-built-a-production-grade-kubernetes-platform-in-48-hours-db5629fba0e3)

요청 하나가 많은 대상에 알림을 보낼 때는 애플리케이션·저장소·외부 발송 업체 각각의 처리 한도가 다릅니다. 접수량과 실제 전송 속도를 구분합니다. [대량 알림 전송 설계 · 공개 부분](https://codefarm0.medium.com/system-design-interview-how-would-you-send-1-million-notifications-without-overwhelming-your-5a59b723127d)

데이터가 쌓인 뒤 기본키 인덱스를 사용하는 같은 쿼리의 지연이 커진 사례입니다. 실행 계획과 버퍼 읽기 수를 먼저 비교해야 키 형식 변경이 실제 문제를 해결할지 판단할 수 있습니다. [UUID 기본키와 저장 비용 · 공개 부분](https://medium.com/@ArkProtocol1/after-3-years-and-200m-rows-i-finally-stopped-using-uuids-as-primary-keys-36f1f48f291b)
