---
slug: ecs-iam-roles
title: "ECS 배포에서 IAM 역할을 고르는 기준"
date: 2026-10-15
description: "배포 작업, 컨테이너 시작, 애플리케이션 실행 중 AWS를 호출하는 주체를 구분합니다."
categories: [Software]
tags: [AWS]
---

보고서를 만드는 프로그램에 S3 쓰기 권한을 줬는데, 앱은 여전히 접근 거부를 받습니다. 정책에 적은 동작과 대상 객체 범위가 정확해도, 그 정책을 어느 역할에 붙였는지에 따라 결과가 달라집니다. 먼저 실패한 AWS API를 누가 호출했는지 확인합니다.

## 배포할 때, 시작할 때, 실행 중일 때

ECS 배포에서는 시점마다 AWS를 호출하는 주체가 다르고, 주체마다 쓰는 역할도 다릅니다.

| 시점 | AWS를 호출하는 주체 | 필요한 권한의 예 |
| --- | --- | --- |
| 새 버전을 배포할 때 | CI에서 임시 자격 증명을 받은 배포 역할 | 이미지 업로드, 태스크 정의 등록과 서비스 갱신 |
| 태스크를 띄울 때 | ECS 에이전트가 사용하는 태스크 실행 역할 | 사설 이미지 가져오기, 시작 시 비밀값 읽기, 로그 보내기 |
| 보고서를 저장할 때 | 컨테이너 안의 코드가 사용하는 태스크 역할 | 결과를 저장할 S3 객체 경로에 쓰기 |

예를 들어 두 번째 행의 태스크 실행 역할에 S3 쓰기 권한을 추가해도, 세 번째 행의 프로그램에는 그 자격 증명이 전달되지 않습니다. 컨테이너 안의 코드가 받는 것은 태스크 역할의 자격 증명입니다. 반대로 컨테이너가 시작되기 전에 이미지 인증이 실패했다면, 앱이 쓰는 태스크 역할을 넓혀도 해결되지 않습니다. [ECS 태스크 실행 역할](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)

## CI가 역할을 맡는 과정

GitHub Actions는 OIDC(OpenID Connect, 토큰으로 신원을 증명하는 표준)로 받은 토큰을 AWS의 임시 자격 증명과 바꿔 배포 역할을 맡습니다. 토큰 교환은 AWS STS(임시 자격 증명을 발급하는 서비스)가 처리합니다. 이때 역할에 붙은 두 정책이 서로 다른 것을 정합니다.

**신뢰 정책**은 누가 이 역할을 맡을 수 있는지 정합니다. 어느 발급자가 만든 어떤 토큰을 받아들일지 적습니다. 예를 들어 토큰의 대상 서비스(`aud`)와, 허용할 저장소·브랜치 또는 배포 환경(`sub`)을 제한합니다. **권한 정책**은 역할을 맡은 뒤 무엇을 할 수 있는지 정합니다. 호출할 동작과 대상을 적습니다. 워크플로에 적는 `id-token: write`는 토큰을 요청할 수 있게 할 뿐이고, 실제 배포 범위는 AWS 쪽 역할이 정합니다. [GitHub Actions와 AWS의 OIDC 연동](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

![GitHub Actions의 OIDC 교환도. 워크플로가 발급받은 JWT와 맡을 역할을 클라우드에 제시하고 해당 역할의 임시 자격 증명을 받는다.](/img/development-notes/github-actions-role-exchange.png)

*3번 화살표는 GitHub에서 클라우드로 향합니다. AWS에서는 STS가 토큰과 역할의 신뢰 조건을 확인합니다. 4번은 그 결과로 워크플로가 받는 임시 자격 증명입니다. 이 교환까지 성공했는데 ECR 업로드에서 거부됐다면, 신뢰 정책이 아니라 배포 역할의 권한과 대상 저장소를 확인할 차례입니다. [GitHub Docs의 OIDC 원본 도식](https://github.com/github/docs/blob/65078419f0c9041fbb2540a2d561b490af7d558c/assets/images/help/actions/oidc-architecture.png) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)*

## 설정값의 수명도 확인하기

비밀값을 환경변수로 넣었다면 그 값이 언제 정해지는지도 확인합니다. ECS가 Secrets Manager의 값을 컨테이너 환경변수로 넣으면, 값은 컨테이너가 시작할 때 정해집니다. 따라서 저장된 비밀을 교체해도 실행 중인 프로세스는 이전 값을 그대로 씁니다. 이 방식에서는 새 태스크를 시작해야 새 값이 들어갑니다. 시작할 때 설정을 검증하는 로그에는 비밀값을 남기지 말고, 필요한 항목의 이름과 누락 여부만 기록하면 됩니다. [ECS 환경변수에 Secrets Manager 값 주입하기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html)

접근 거부든 설정값 문제든, 어느 시점에 어떤 주체가 관여하는지 먼저 구분하면 고칠 곳이 보입니다.
