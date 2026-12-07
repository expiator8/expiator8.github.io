---
slug: blue-green-release-evidence
title: "블루·그린 배포에서 전환 버튼을 누르기 전에"
date: 2026-10-22
description: "테스트 트래픽, 서비스 선택자, 데이터 호환성과 CI 검사 결과가 각각 무엇을 확인해 주는지 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

블루·그린 배포(blue-green deployment)는 현재 버전(blue)과 새 버전(green)을 함께 띄워 두고, 확인이 끝나면 일반 트래픽을 green으로 한 번에 넘기는 방식입니다. 버전을 알려 주는 `/version` 페이지를 두 주소에서 열어 봅니다. 일반 주소에서는 `blue`가, 새 버전을 미리 확인하는 미리보기 주소에서는 `green`이 반환됩니다. 두 색이 나뉜 것을 보고 green을 정식 버전으로 올리는 승격(promotion) 버튼을 눌러도 될까요? `/version`이 알려 주는 것은 어느 코드가 응답했는지뿐입니다. 그 코드가 올바른 결과를 만드는지, 기존 데이터와 함께 동작하는지는 다른 증거로 확인해야 합니다.

## 전환 전에 두 주소에서 같은 요청 보내기

전환 전에는 두 주소에 같은 요청을 보내 버전과 실제 결과를 함께 확인합니다. 예시 앱은 관측소 번호를 받아 최근 측정값을 돌려줍니다. 시험에는 실제 알림을 보내지 않는 고정 관측소 하나를 씁니다. 이 관측소를 조회하면 `온도 18.5°C, 측정 시각 09:00`이 나와야 합니다. 주소와 시각은 설명을 위해 정한 값입니다.

| 점검하는 경로 | 전환 전 기대 결과 | 실패 시 해석 |
| --- | --- | --- |
| 일반 서비스의 `/version` | blue | 일반 트래픽이 어느 파드로 가는지부터 확인 |
| 미리보기 서비스의 `/version` | green | 미리보기 서비스의 선택자나 이미지 확인 |
| 미리보기의 측정값 조회 | 18.5°C, 09:00 | 버전이 맞아도 설정이나 데이터를 읽는 방식이 어긋났을 수 있음 |
| 잘못된 관측소 번호 조회 | 일반 서비스와 같은, 약속한 오류 응답 | 성공 요청만 점검하면 놓치는 오류 응답 형식의 변경 |

두 주소가 모두 blue를 가리킨다면 미리보기 검사가 성공해도 새 버전에 대한 증거는 되지 못합니다. Kubernetes Service는 선택자(selector)에 적힌 레이블과 일치하는 파드들로 요청을 보냅니다. Argo Rollouts의 블루·그린 전략을 쓰면 활성 서비스(active service)와 미리보기 서비스(preview service)가 각각 어느 리비전을 가리킬지 Argo Rollouts가 관리합니다. 이때는 사람이 선택자를 직접 바꾸는 예시의 방식과 섞어 쓰지 않습니다. 선택자를 바꾸는 주체가 둘로 나뉘면 안 되기 때문입니다. [Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/) · [Argo Rollouts 블루·그린 전략](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/)

![블루·그린 전환 전후의 일반 요청과 미리보기 요청 경로](/img/development-notes/blue-green-routing.webp)

*전환 직후 새로 들어온 일반 요청이 green에 도달하는지 확인합니다. 이미 열려 있던 연결은 따로 관찰해야 합니다.*

## 전환 뒤에 확인할 세 가지

전환 뒤에는 새 연결, 기존 연결, Service를 거치지 않는 소비자를 각각 확인합니다. 첫째, 새 연결로 `/version`과 측정값 조회를 함께 호출해 기록합니다. 일반 주소에서 green이 나오고, 측정값도 기대값과 같아야 합니다. 둘째, 전환 전에 blue와 맺어 둔 연결이 어떻게 끝나는지 확인합니다. Service가 새 파드를 고르는 일과 기존 연결이 정상적으로 끝나는 일은 별개의 결과입니다. 셋째, 알림 워커처럼 Service를 거치지 않는 소비자가 어느 버전으로 실행 중인지 확인합니다. 웹 트래픽만 green으로 보냈다면 blue와 green이 같은 큐를 동시에 소비하고 있을 수 있습니다.

쓰기 시험은 더 조심해야 합니다. blue와 green은 실제 저장소와 외부 서비스를 함께 쓰고 있을 수 있습니다. 그래서 배포 중에 관측값을 고치거나 시험 알림을 보내면 그 효과가 실제 환경에 남습니다. 따라서 쓰기·발송 시험은 읽기 시험과 달리 실제 환경과 분리할 조건을 따로 마련합니다. 사고가 나서 Service가 다시 blue를 선택하게 되돌려도, green이 이미 바꾼 데이터와 이미 보낸 알림은 원래대로 돌아가지 않습니다.

## 승격 기록에 남길 것

승격 기록에는 빌드·테스트 통과, 미리보기 검증, 트래픽 전환, 실제 업무 결과 확인을 각각의 시각으로 따로 남깁니다. 서로 다른 사실을 확인하기 때문입니다. CI 도구를 옮길 때도 옮긴 뒤의 검사가 이전과 같은 조건을 확인하는지 대조해야 합니다. 변이 테스트(mutation testing)는 코드 일부를 일부러 바꿨을 때 기존 테스트가 그 변화를 잡아내는지 확인합니다. 하지만 일반 주소가 새 파드를 가리키는지는 확인해 주지 않습니다.

결국 전환 버튼을 누를 근거는 `/version`의 색이 아니라, 새 버전이 올바른 결과를 내고 기존 데이터·소비자와 함께 동작한다는 기록입니다. 장애가 나서 되돌릴 사람도 마지막 정상 이미지만 알아서는 부족합니다. **마지막으로 확인한 사용자 결과와 데이터에 남은 효과**를 함께 알아야 합니다.

## 함께 읽은 글

- **트래픽 전환과 실습**  [Usama Malik의 Minikube 실습 · 미리보기](https://blog.devops.dev/how-to-implement-blue-green-deployments-in-kubernetes-using-minikube-a494910c0474) · [Muhammad Afzal의 Minikube 실습 · 미리보기](https://medium.com/@imafzal/how-to-implement-blue-green-deployments-in-kubernetes-using-minikube-0809ca1c6031) · [Argo Rollouts의 블루·그린 배포 · 미리보기](https://medium.com/kotaicode/blue-green-deployments-in-kubernetes-using-argo-rollouts-b90d5615969f) · [Argo CD와 레이블 전환 · 미리보기](https://medium.com/curious-devs-corner/argo-cd-blue-green-deployments-in-kubernetes-full-guide-33510e467c8e) · [Kubernetes 트래픽 전환 원문 · 본문 미확인](https://shivanksingh01.medium.com/blue-green-deployments-in-kubernetes-how-traffic-switches-without-downtime-58b50e859673)
- **CI·검사·후속 작업**  [Pipedrive의 GitHub Actions 전환](https://medium.com/pipedrive-engineering/all-aboard-the-github-actions-express-pipedrives-big-ci-cd-switch-part-2-fcacf834afd2) · [변경 코드에 대한 PIT 변이 테스트](https://medium.com/trendyol-tech/pit-mutation-testing-on-ci-cd-pipeline-1298f355bae5) · [Databricks 배포 이후 잡 실행 · 미리보기](https://medium.com/databrickscommunity/databricks-dabs-ci-cd-4-ways-to-automate-your-deployments-6a732d9e928c)
