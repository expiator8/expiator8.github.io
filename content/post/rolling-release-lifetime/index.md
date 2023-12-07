---
slug: rolling-release-lifetime
title: "롤링 배포에서 마지막 요청은 언제 끝날까?"
date: 2026-10-22
description: "컨테이너 교체 중 새 연결, 이미 시작한 요청, 인프라 밖에 남은 작업을 나눠 관찰합니다."
categories: [Software]
tags: [개발 노트]
---

기존 파드 A에서 파일 다운로드를 시작했습니다. 평소 약 20초 걸리는 크기라고 가정합니다. 다운로드 도중 배포를 시작했고 새 파드 B의 준비 상태 검사도 통과했습니다. 두 번째 브라우저에서 새 파일을 받을 수 있더라도 첫 번째 다운로드는 중간에 끊겼을 수 있습니다.

## 두 클라이언트로 나눠 보는 교체 과정

| 시점 | 이미 연결된 클라이언트 | 새 요청을 보내는 클라이언트 |
| --- | --- | --- |
| A만 실행 중 | A에서 긴 파일 다운로드 시작 | 짧은 상태 요청은 A에 도착 |
| B가 기동 중 | A가 다운로드를 계속 전송 | B의 준비 상태가 성공하기 전에는 보통 A가 처리 |
| B가 준비되고 A가 종료 단계 진입 | A가 진행 중인 연결을 마칠 기회가 필요 | 라우팅 변경이 전파되면 B로 연결 |
| A가 종료되고 교체 완료 | 받은 파일의 바이트 수와 해시 확인 | B에서 새 요청이 정상 완료되는지 확인 |

준비 상태 검사는 B에 새 트래픽을 보낼 수 있는지 판단하는 신호입니다. 기존 연결을 A에서 B로 옮기지는 않습니다. 또한 A가 종료 단계에 들어가면 엔드포인트 상태 변경과 노드에서의 프로세스 종료 처리가 진행되지만, 외부 로드 밸런서까지 즉시 같은 상태를 본다고 가정할 수는 없습니다. [Kubernetes 파드 종료 과정](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [준비 상태 검사](https://kubernetes.io/docs/concepts/workloads/pods/probes/)

![Kubernetes 공식 튜토리얼에서 기존 복제본과 새 복제본을 교체하는 중간 단계](/img/development-notes/kubernetes-rolling-update.svg)

*이 그림은 롤링 업데이트 중 파드 구성을 보여 줍니다. 이미 시작한 다운로드의 완주 여부는 클라이언트에서 따로 확인합니다. 그림은 [Kubernetes 문서 기여자](https://kubernetes.io/docs/tutorials/kubernetes-basics/update/update-intro/)의 원본이며 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)을 따릅니다.*

## 실험에서 남길 네 가지 기록

테스트용 파일의 크기와 해시를 미리 적습니다. 첫 번째 클라이언트의 자동 재시도를 끄거나 각 시도를 별도 기록하고, A가 응답을 시작한 것을 확인한 뒤 롤링 교체를 시작합니다. 동시에 짧은 요청을 반복하며 **시각, 응답한 파드 또는 릴리스 표식, HTTP 결과, 다운로드한 바이트 수**를 남깁니다.

예를 들어 첫 다운로드의 HTTP 헤더에 200이 찍혔더라도 파일이 절반만 도착했다면 실패입니다. 새 요청들만 보면 성공처럼 보입니다. 반대로 파일 두 개가 모두 온전해도 새 요청 중 일부에서 연결 거절이 발생했다면 엔드포인트 전파나 종료 시점에 생긴 공백을 조사합니다. 서버 쪽에는 종료 신호 수신 시각, 진행 중 요청 수, 마지막 요청 완료 시각을 남겨 두 클라이언트의 기록과 대조합니다.

짧은 요청이 매번 성공해도 줄곧 A만 대답했다면 A의 연결 종료 시점을 판단하기에는 이릅니다. DevOps voice가 보여 준 예처럼 새 이미지의 태그를 가져올 수 없으면 B는 `ImagePullBackOff`에 머물고, 기존 복제본이 요청을 계속 처리할 수 있습니다. `kubectl rollout status deployment/downloads`로 교체가 끝났는지 보고, `kubectl get rs`로 어느 ReplicaSet에 준비된 복제본이 있는지 확인합니다. 배포가 멈춘 경우와 교체는 끝났는데 전송이 중단된 경우는 같은 ‘다운로드 실패’ 통계로 묶어서는 원인을 찾기 어렵습니다.

## 유예 시간만 늘리면 될까

앱이 종료 신호를 받자마자 프로세스를 끝내면 유예 시간이 길어도 연결은 끊깁니다. 새 작업 수락을 줄이고 이미 받은 작업이 끝날 때까지 기다리도록 앱 서버가 동작해야 합니다. `preStop`을 사용한다면 이 훅이 쓰는 시간도 종료 유예 시간에 포함됩니다. 반대로 무기한 지속되는 스트림을 모두 기다리는 전략은 교체 자체를 끝내지 못할 수 있어 재연결이나 이어받기 계약이 필요합니다.

긴 HTTP 응답, 백그라운드 큐 작업, 장비에 이미 내린 물리 명령에는 서로 다른 완료 신호가 있습니다. 같은 배포 도구를 사용해도 사용 중단을 정의할 지표를 각 작업의 실제 소비자 가까이에 두어야 합니다.

## 함께 읽은 글

- **요청 수명과 롤링 교체**  [롤링 배포·DB·롤백](https://medium.com/@gohilkosha/ship-without-breaking-how-zero-downtime-deployments-actually-work-aa6ccb8a31e7) · [Kubernetes Deployment의 교체 전략 · 저자 공유 전문](https://medium.com/write-a-catalyst/kubernetes-deployments-rolling-updates-rollbacks-zero-downtime-deployments-complete-guide-1eee3cc18230) · [파드 종료와 요청 전달의 시간차](https://medium.com/hamburger-berater-team/achieving-zero-downtime-in-kubernetes-d9e3e5b5927c)
- **실행 환경별 교체**  [Rails와 Kamal 배포 사례 · 미리보기](https://codescaptain.medium.com/deploy-rails-8-with-kamal-2-zero-downtime-ci-cd-d6033ec56802) · [사설 서버의 배포 자동화 · 미리보기](https://medium.com/@chandraarcychan/building-a-secure-zero-downtime-ci-cd-pipeline-to-a-private-homelab-f77c8c377bf1)
- **물리 장비·운영 중 작업**  [물류 설비의 배포와 현장 관측](https://medium.com/@InditexTech/engineering-zero-downtime-deployments-for-large-scale-industrial-automation-3d4a8d00a7fa) · [실행 중 교체와 작업 일관성](https://medium.com/@lanceharvieruntime/zero-downtime-live-patching-dynamic-in-memory-function-replacement-for-mission-critical-edge-086672c2d960)
