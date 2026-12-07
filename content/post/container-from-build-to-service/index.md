---
slug: container-from-build-to-service
title: "컨테이너는 어느 단계에서 배포된 버전이 될까?"
date: 2026-02-24
description: "Next.js와 NestJS 배포 연재를 이미지, CI 자격 증명, 실행 환경, 트래픽 전환의 순서로 읽습니다."
categories: [Software]
tags: [개발 노트]
---

이미지 저장소에 오늘 날짜의 태그가 생겼는데 접속하면 어제 화면이 보입니다. 빌드가 성공하고 컨테이너가 교체되고 사용자 요청이 그 컨테이너로 향하는 과정은 서로 다른 단계입니다.

## 같은 이미지를 다시 만들 수 있는가

NestJS 컨테이너화 글은 서버에 직접 Node와 의존성을 설치하면서 생기는 환경 차이에서 출발합니다. 빌드에 꼭 필요한 파일과 실행에 필요한 파일을 나눠 놓으면 어느 단계가 실패했는지도 좁힐 수 있습니다. 운영용 Docker 체크리스트에서는 로컬에서 한 번 뜬 컨테이너가 반복적으로 재시작하는 상황을 출발점으로 삼습니다. [NestJS의 로컬·운영 실행 환경](https://medium.com/@silverskytechnology/from-local-to-production-dockerizing-a-nestjs-api-e7d35ea2542d) · [운영 컨테이너 체크리스트 · 미리보기](https://levelup.gitconnected.com/12-docker-best-practices-every-developer-should-follow-in-production-fdadd3976f4a)

Next.js 배포 연재의 첫 글은 Terraform으로 이미지 저장소를 만들고 이미지를 푸시합니다. 마지막 글은 동일한 앱의 Dockerfile을 다시 살펴 배포용 이미지를 다듬습니다. 이미지가 존재하는지, 예상한 명령으로 부팅하는지, 배포된 다이제스트가 맞는지를 각각 확인할 수 있습니다. [Next.js 1편 · ECR과 이미지](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-1-4-6216e58dcb89) · [Next.js 4편 · 운영 Dockerfile](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-4-4-94713de71df1)

## 누가 실행 환경을 바꾸는가

연재의 두 번째 글은 GitHub Actions와 AWS 사이의 OIDC 인증을, 세 번째 글은 Fargate 실행 환경을 Terraform으로 준비하는 과정을 다룹니다. CI가 인증됐더라도 해당 역할에 없는 작업은 실패합니다. 서비스가 이미지를 가져오지 못하는 경우에는 CI가 이미지를 올릴 때 사용한 권한과 태스크를 시작할 때의 권한을 따로 봐야 합니다. [Next.js 2편 · 워크플로 인증](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-2-4-36caa082676a) · [Next.js 3편 · Fargate 구성](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-3-4-1b200b961502)

NestJS 배포 연재도 이미지를 ECR에 올리는 일에서 시작해 ECS의 실행 환경과 배포 파이프라인으로 옮겨 갑니다. 따라서 문제를 재현할 때에는 저장소의 이미지, 실행된 태스크, 서비스가 실제로 연결한 태스크의 순서로 버전 표식을 비교하면 됩니다. 오류가 처음 발생한 단계와 가장 최근에 성공한 단계를 분리할 수 있습니다. [NestJS 1편 · 이미지 업로드 · 미리보기](https://towardsaws.com/deploying-nestjs-app-a-step-by-step-guide-from-dockerization-to-aws-ecs-with-ecr-fargate-07fbe7c3f8c3) · [NestJS 2편 · ECS 실행 · 미리보기](https://towardsaws.com/mastering-nestjs-deployment-on-aws-ecs-docker-ecr-and-ci-cd-explained-part-2-4d40865428ab) · [NestJS 3편 · 배포 파이프라인 · 미리보기](https://towardsaws.com/mastering-nestjs-deployment-on-aws-ecs-docker-ecr-and-ci-cd-explained-part-3-e82aa5340e62)
