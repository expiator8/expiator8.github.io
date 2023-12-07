---
slug: blue-green-release-evidence
title: "블루·그린 배포에서 전환 버튼을 누르기 전에"
date: 2026-10-22
description: "테스트 트래픽, 서비스 선택자, 데이터 호환성과 CI 검사 결과가 각각 무엇을 확인해 주는지 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

상태 페이지가 두 개 있습니다. 일반 주소에서는 `blue`, 미리보기 주소에서는 `green`이 반환됩니다. 두 색이 나뉜 것을 보고 승격 버튼을 눌러도 될까요? `/version`은 어느 코드가 응답했는지만 말해 줍니다. 그 코드가 올바른 결과를 만들고 기존 데이터와 함께 동작하는지는 다른 증거가 필요합니다.

## 전환 전에 두 주소에서 같은 요청 보내기

예시 앱의 기능은 관측소 번호로 최근 측정값을 읽는 것입니다. 실제 알림을 전송하지 않는 고정된 시험 관측소 하나를 준비합니다. 고정 입력에 대한 기대값은 `온도 18.5°C, 측정 시각 09:00`입니다. 주소와 시각은 설명용입니다.

| 점검하는 경로 | 전환 전 기대 결과 | 실패 시 해석 |
| --- | --- | --- |
| 일반 서비스의 `/version` | blue | 현재 트래픽의 대상부터 확인 |
| 미리보기 서비스의 `/version` | green | 미리보기 선택자 또는 이미지 확인 |
| 미리보기의 측정값 조회 | 18.5°C, 09:00 | 버전이 맞아도 설정·읽기 계약은 다를 수 있음 |
| 잘못된 관측소 번호 조회 | 일반 서비스와 약속한 동일 오류 응답 | 성공 경로만 점검하면 놓치는 계약 변경 |

두 주소가 모두 blue를 가리키면 미리보기 검사가 성공해도 신버전에 대한 증거가 없습니다. Kubernetes Service는 선택자와 맞는 파드 집합을 대상으로 삼습니다. Argo Rollouts의 블루·그린 전략은 활성 서비스와 미리보기 서비스가 향하는 리비전을 관리하므로, 수동으로 선택자를 바꾸는 예시와 제어 주체를 혼용하지 않습니다. [Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/) · [Argo Rollouts 블루·그린 전략](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/)

![블루·그린 전환 전후의 일반 요청과 미리보기 요청 경로](/img/development-notes/blue-green-routing.webp)

*전환 직후 새로 들어온 일반 요청이 green에 도달하는지 확인합니다. 이미 열려 있던 연결은 별도의 관찰 대상입니다.*

## 전환 뒤에는 세 개의 관측이 필요하다

먼저 새 연결의 `/version`과 측정값 조회를 함께 기록합니다. 일반 서비스에서 green이 나오면서 같은 관측값이 반환돼야 합니다. 다음으로 전환 전에 blue와 맺은 연결을 확인합니다. 서비스가 새 파드를 선택하는 것과 기존 연결이 정상적으로 끝나는 것은 별개의 결과입니다. 마지막으로 알림 워커처럼 Service를 거치지 않는 소비자가 어느 버전으로 실행되는지 확인합니다. 웹 트래픽만 green으로 보내도 blue와 green이 같은 큐를 동시에 소비할 수 있습니다.

배포 중 관측값을 고치거나 시험 알림을 발송하면 두 환경이 실제 저장소와 외부 서비스를 공유할 수 있습니다. 고정 입력을 읽는 시험과 쓰기·발송 시험은 격리 조건을 따로 마련해야 합니다. 사고가 나서 서비스 선택을 blue로 되돌려도 green이 이미 수정한 데이터나 보낸 알림은 이전 상태로 돌아가지 않습니다.

## 승격을 기록할 때 무엇이 남는가

빌드와 테스트 통과, 미리보기 검증, 트래픽 전환, 실제 업무 결과 확인을 서로 다른 시각으로 기록합니다. CI를 옮기는 과정에서도 각 검사가 같은 조건을 다루는지 확인해야 합니다. 변이 테스트는 일부 코드 동작을 의도적으로 바꿨을 때 기존 테스트가 그것을 잡는지 확인할 수 있지만, 일반 주소가 새 파드를 가리키는지 대신 확인해 주지는 않습니다. 장애 시 되돌릴 사람은 마지막 정상 이미지뿐 아니라 **마지막으로 확인한 사용자 결과와 남은 데이터 효과**를 알아야 합니다.

## 함께 읽은 글

- **트래픽 전환과 실습**  [Usama Malik의 Minikube 실습 · 미리보기](https://blog.devops.dev/how-to-implement-blue-green-deployments-in-kubernetes-using-minikube-a494910c0474) · [Muhammad Afzal의 Minikube 실습 · 미리보기](https://medium.com/@imafzal/how-to-implement-blue-green-deployments-in-kubernetes-using-minikube-0809ca1c6031) · [Argo Rollouts의 블루·그린 배포 · 미리보기](https://medium.com/kotaicode/blue-green-deployments-in-kubernetes-using-argo-rollouts-b90d5615969f) · [Argo CD와 레이블 전환 · 미리보기](https://medium.com/curious-devs-corner/argo-cd-blue-green-deployments-in-kubernetes-full-guide-33510e467c8e) · [Kubernetes 트래픽 전환 원문 · 본문 미확인](https://shivanksingh01.medium.com/blue-green-deployments-in-kubernetes-how-traffic-switches-without-downtime-58b50e859673)
- **CI·검사·후속 작업**  [Pipedrive의 GitHub Actions 전환](https://medium.com/pipedrive-engineering/all-aboard-the-github-actions-express-pipedrives-big-ci-cd-switch-part-2-fcacf834afd2) · [변경 코드에 대한 PIT 변이 테스트](https://medium.com/trendyol-tech/pit-mutation-testing-on-ci-cd-pipeline-1298f355bae5) · [Databricks 배포 이후 잡 실행 · 미리보기](https://medium.com/databrickscommunity/databricks-dabs-ci-cd-4-ways-to-automate-your-deployments-6a732d9e928c)
