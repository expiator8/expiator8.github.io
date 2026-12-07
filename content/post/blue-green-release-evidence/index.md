---
slug: blue-green-release-evidence
title: "블루·그린 배포에서 전환 버튼을 누르기 전에"
date: 2026-10-22
description: "테스트 트래픽, 서비스 선택자, 데이터 호환성과 CI 검사 결과가 각각 무엇을 확인해 주는지 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

서로 다른 배포 두 개에서 한쪽은 ‘파랑’, 다른 쪽은 ‘초록’이라고 응답하게 만들어 봅니다. 테스트 요청은 초록에, 일반 요청은 파랑에 도착합니다. 이제 트래픽을 초록으로 바꿀 때 무엇이 검증된 셈일까요?

## 실행 중인 버전과 요청이 도착하는 버전

Kubernetes에서는 두 버전의 파드를 동시에 띄워 두고 Service가 선택하는 레이블을 바꿀 수 있습니다. Minikube 예제 두 편은 같은 이름의 기법을 다른 작성자의 실습으로 보여 줍니다. 전환 뒤 새 요청이 초록에 도착했는지와 전환 전에 맺어진 연결이 어떻게 끝났는지는 별도로 관찰해야 합니다. [Usama Malik의 Minikube 실습 · 미리보기](https://blog.devops.dev/how-to-implement-blue-green-deployments-in-kubernetes-using-minikube-a494910c0474) · [Muhammad Afzal의 Minikube 실습 · 미리보기](https://medium.com/@imafzal/how-to-implement-blue-green-deployments-in-kubernetes-using-minikube-0809ca1c6031)

Argo Rollouts의 블루·그린 방식과 Argo CD로 배포 설정을 동기화하면서 선택자를 전환하는 방법은 관리하는 대상이 다릅니다. 현재 서비스와 미리보기 서비스가 어느 버전을 가리키는지 기록하면 관측 결과를 되짚기 쉽습니다. Kubernetes의 트래픽 전환을 다룬 별도의 저장 주소는 본문을 확인하지 못했습니다. [Argo Rollouts의 블루·그린 배포 · 미리보기](https://medium.com/kotaicode/blue-green-deployments-in-kubernetes-using-argo-rollouts-b90d5615969f) · [Argo CD와 레이블 전환 · 미리보기](https://medium.com/curious-devs-corner/argo-cd-blue-green-deployments-in-kubernetes-full-guide-33510e467c8e) · [Kubernetes 트래픽 전환 원문 · 본문 미확인](https://shivanksingh01.medium.com/blue-green-deployments-in-kubernetes-how-traffic-switches-without-downtime-58b50e859673)

## 검사 결과로 알 수 있는 것

CI 플랫폼을 갈아타는 동안에는 애플리케이션 코드가 같아도 빌드·테스트·배포 권한이 달라질 수 있습니다. Pipedrive 사례에서는 CI를 옮기면서 파이프라인의 어느 단계에서 작업 완료를 확인할지도 다시 정합니다. 검사가 초록이어도 어떤 결함을 잡을 수 있는지는 다른 문제입니다. PIT의 변이 테스트는 조건 등을 바꾼 프로그램에서 기존 테스트가 실제로 실패하는지 살핍니다. 변경 범위 위주로 돌리는 방식은 대기 시간을 줄이는 대신 검사한 범위를 명시해야 합니다. [Pipedrive의 GitHub Actions 전환](https://medium.com/pipedrive-engineering/all-aboard-the-github-actions-express-pipedrives-big-ci-cd-switch-part-2-fcacf834afd2) · [변경 코드에 대한 PIT 변이 테스트](https://medium.com/trendyol-tech/pit-mutation-testing-on-ci-cd-pipeline-1298f355bae5)

데이터 작업을 배포했다면 잡 정의 갱신과 그 잡이 올바른 데이터를 만든 시점을 구분합니다. 테스트 버전이 실제 저장소에 기록할 수 있는 경우에는 트래픽을 예전 버전으로 돌려도 이미 쓴 값은 사라지지 않습니다. 따라서 배포 승인에는 준비 상태 확인, 독립된 시험 요청, 롤백 후에도 유지해야 할 데이터 조건을 따로 둡니다. [Databricks 배포 이후 잡 실행 · 미리보기](https://medium.com/databrickscommunity/databricks-dabs-ci-cd-4-ways-to-automate-your-deployments-6a732d9e928c)
