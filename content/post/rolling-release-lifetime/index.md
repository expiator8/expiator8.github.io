---
slug: rolling-release-lifetime
title: "롤링 배포에서 마지막 요청은 언제 끝날까?"
date: 2026-10-22
description: "컨테이너 교체 중 새 연결, 이미 시작한 요청, 인프라 밖에 남은 작업을 나눠 관찰합니다."
categories: [Software]
tags: [개발 노트]
---

롤링 배포(rolling update)는 기존 파드를 새 파드로 조금씩 바꿔 가는 방식입니다. 기존 파드 A에서 파일 다운로드를 시작했다고 합시다. 평소 20초쯤 걸리는 크기입니다. 다운로드 도중에 배포가 시작됐고, 새 파드 B는 트래픽을 받아도 되는지 확인하는 준비 상태 검사(readiness probe)를 통과했습니다. 두 번째 브라우저에서 새 파일을 받을 수 있더라도 첫 번째 다운로드는 중간에 끊겼을 수 있습니다.

## 두 클라이언트로 나눠 보는 교체 과정

교체 과정을 두 클라이언트의 입장에서 따로 봅니다.

| 시점 | 이미 연결된 클라이언트 | 새 요청을 보내는 클라이언트 |
| --- | --- | --- |
| A만 실행 중 | A에서 긴 파일 다운로드 시작 | 짧은 상태 요청은 A에 도착 |
| B가 기동 중 | A가 다운로드를 계속 전송 | B가 준비 상태 검사를 통과하기 전에는 보통 A가 처리 |
| B가 준비되고 A가 종료 단계 진입 | A가 진행 중인 연결을 마칠 시간이 필요 | 라우팅 변경이 전파되면 B로 연결 |
| A가 종료되고 교체 완료 | 받은 파일의 바이트 수와 해시 확인 | B에서 새 요청이 정상 완료되는지 확인 |

준비 상태 검사는 B에 새 트래픽을 보내도 되는지 판단하는 신호일 뿐입니다. 이미 A와 맺은 연결을 B로 옮겨 주지는 않습니다. A가 종료 단계에 들어가면 두 가지가 진행됩니다. A를 트래픽 대상 목록(엔드포인트)에서 빼는 일과, 노드가 A의 프로세스를 종료하는 일입니다. 외부 로드 밸런서가 이 변경을 즉시 반영한다고 가정할 수는 없습니다. [Kubernetes 파드 종료 과정](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) · [준비 상태 검사](https://kubernetes.io/docs/concepts/workloads/pods/probes/)

![Kubernetes 공식 튜토리얼에서 기존 복제본과 새 복제본을 교체하는 중간 단계](/img/development-notes/kubernetes-rolling-update.svg)

*이 그림은 롤링 업데이트 중 파드 구성을 보여 줍니다. 이미 시작한 다운로드의 완주 여부는 클라이언트에서 따로 확인합니다. 그림은 [Kubernetes 문서 기여자](https://kubernetes.io/docs/tutorials/kubernetes-basics/update/update-intro/)의 원본이며 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)을 따릅니다.*

## 실험에서 남길 네 가지 기록

먼저 테스트용 파일의 크기와 해시를 적어 둡니다. 첫 번째 클라이언트의 자동 재시도는 끄거나, 시도할 때마다 따로 기록합니다. A가 응답을 보내기 시작한 것을 확인한 뒤 롤링 교체를 시작합니다. 그동안 짧은 요청을 반복하며 **시각, 응답한 파드 또는 릴리스 표식, HTTP 결과, 다운로드한 바이트 수**를 남깁니다.

첫 다운로드의 응답 상태가 200이었더라도 파일이 절반만 도착했다면 실패입니다. 새 요청 기록만 보면 이 실패는 성공처럼 보입니다. 반대로 두 파일이 모두 온전한데 새 요청 일부에서 연결 거절이 났다면, 엔드포인트 변경이 전파되는 동안이나 A가 종료되는 시점에 생긴 공백을 조사합니다. 서버 쪽에는 종료 신호를 받은 시각, 진행 중이던 요청 수, 마지막 요청이 끝난 시각을 남겨 두 클라이언트의 기록과 대조합니다.

짧은 요청이 매번 성공해도 줄곧 A만 응답했다면 교체가 아직 일어나지 않았을 수 있습니다. 이때는 A의 연결 종료 시점을 판단하기 이릅니다. DevOps voice가 [Kubernetes Deployment의 교체 전략을 정리한 글](https://medium.com/write-a-catalyst/kubernetes-deployments-rolling-updates-rollbacks-zero-downtime-deployments-complete-guide-1eee3cc18230)에서 보여 준 예처럼, 새 이미지 태그를 가져오지 못하면 B는 이미지 받기를 계속 재시도하는 `ImagePullBackOff` 상태에 머뭅니다. 그동안 기존 복제본이 요청을 계속 처리합니다. 교체가 끝났는지는 `kubectl rollout status deployment/downloads`로 보고, 준비된 복제본이 어느 ReplicaSet에 있는지는 `kubectl get rs`로 확인합니다. 배포가 멈춘 경우와 교체는 끝났지만 전송이 끊긴 경우를 같은 ‘다운로드 실패’ 통계로 묶으면 원인을 찾기 어렵습니다.

## 유예 시간만 늘리면 될까

유예 시간만 늘려서는 진행 중인 요청을 지킬 수 없습니다. 종료 유예 시간(terminationGracePeriodSeconds)은 종료 신호를 보낸 뒤 프로세스를 강제로 끝내기 전까지 기다려 주는 시간입니다. 앱이 종료 신호를 받자마자 끝나 버리면 유예 시간이 길어도 연결은 끊깁니다. 앱 서버는 종료 신호를 받으면 새 작업을 덜 받고, 이미 받은 작업이 끝날 때까지 기다리도록 동작해야 합니다. 종료 직전에 실행되는 `preStop` 훅을 쓴다면 이 훅이 쓰는 시간도 종료 유예 시간에 포함됩니다. 반대로 끝없이 이어지는 스트림까지 모두 기다리려 하면 교체 자체가 끝나지 않을 수 있습니다. 이런 연결에는 클라이언트가 다시 연결하거나 받던 곳부터 이어받는 약속이 필요합니다.

작업 종류마다 ‘끝났다’를 알려 주는 신호도 다릅니다. 긴 HTTP 응답, 백그라운드 큐 작업, 장비에 이미 내린 물리 명령이 모두 그렇습니다. 그래서 같은 배포 도구를 쓰더라도, 기존 버전을 내려도 되는지는 각 작업의 결과를 실제로 받는 쪽에서 판단해야 합니다. 다운로드라면 그 기준은 파드의 상태가 아니라 클라이언트가 받은 바이트 수와 해시입니다. 준비 상태 검사 통과와 교체 완료는 새 요청에 대한 신호일 뿐, 마지막 요청이 끝났다는 증거가 아닙니다.

## 함께 읽은 글

- **요청 수명과 롤링 교체**  [롤링 배포·DB·롤백](https://medium.com/@gohilkosha/ship-without-breaking-how-zero-downtime-deployments-actually-work-aa6ccb8a31e7) · [Kubernetes Deployment의 교체 전략 · 저자 공유 전문](https://medium.com/write-a-catalyst/kubernetes-deployments-rolling-updates-rollbacks-zero-downtime-deployments-complete-guide-1eee3cc18230) · [파드 종료와 요청 전달의 시간차](https://medium.com/hamburger-berater-team/achieving-zero-downtime-in-kubernetes-d9e3e5b5927c)
- **실행 환경별 교체**  [Rails와 Kamal 배포 사례 · 미리보기](https://codescaptain.medium.com/deploy-rails-8-with-kamal-2-zero-downtime-ci-cd-d6033ec56802) · [사설 서버의 배포 자동화 · 미리보기](https://medium.com/@chandraarcychan/building-a-secure-zero-downtime-ci-cd-pipeline-to-a-private-homelab-f77c8c377bf1)
- **물리 장비·운영 중 작업**  [물류 설비의 배포와 현장 관측](https://medium.com/@InditexTech/engineering-zero-downtime-deployments-for-large-scale-industrial-automation-3d4a8d00a7fa) · [실행 중 교체와 작업 일관성](https://medium.com/@lanceharvieruntime/zero-downtime-live-patching-dynamic-in-memory-function-replacement-for-mission-critical-edge-086672c2d960)
