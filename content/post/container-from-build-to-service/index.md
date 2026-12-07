---
slug: container-from-build-to-service
title: "컨테이너는 어느 단계에서 배포된 버전이 될까?"
date: 2026-02-24
description: "Next.js와 NestJS 배포 연재를 이미지, CI 자격 증명, 실행 환경, 트래픽 전환의 순서로 읽습니다."
categories: [Software]
tags: [개발 노트]
---

`GET /version`이 `r18`을 돌려줘야 하는데 운영에서는 계속 `r17`이 나옵니다. ECR에는 새 이미지가 있고 CI 작업도 성공했습니다. 다시 푸시하기 전에 남겨 둔 이미지 다이제스트, 태스크 정의 리비전, 실행 중인 태스크를 한 줄로 연결해 봅니다. 아래의 짧은 표기는 진단을 위한 가상 값입니다.

## 다이제스트에서 요청까지 따라가기

| 확인 지점 | 이번 배포의 기대값 | 예시 관측값 |
| --- | --- | --- |
| CI가 ECR에 올린 이미지 | 다이제스트 B | B |
| 서비스 배포가 선택한 태스크 정의 | 리비전 18, 이미지 B | 리비전 17, 이미지 A |
| 정상 상태인 태스크의 이미지 | B | A |
| 사용자 요청의 응답 | r18 | r17 |

처음 어긋나는 지점은 두 번째 행입니다. 이미지 업로드까지 성공했으므로 같은 이미지를 다시 만들어도 서비스가 참조하는 리비전은 바뀌지 않습니다. 배포 작업이 실제로 서비스를 갱신했는지, 올바른 서비스와 리비전을 선택했는지, 시작했던 배포가 실패해 돌아갔는지를 서비스 이벤트에서 확인합니다. 같은 태그를 덮어쓰는 팀이라면 태그만 비교해서는 두 빌드를 구분할 수 없습니다. [ECS 태스크 정의의 이미지 지정](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definition_parameters.html)

![Docker 빌드 액션의 출력 표. imageid는 이미지 ID, digest는 이미지 다이제스트, metadata는 빌드 결과 메타데이터다.](/img/development-notes/docker-build-outputs.png)

*Docker의 build-push-action 설명서에서 출력 표를 직접 캡처했습니다. 레지스트리로 푸시한 배포 후보를 기록할 때는 두 번째 행의 digest를 사용합니다. 서비스가 같은 레지스트리 참조를 선택했는지 대조하고, 멀티플랫폼 이미지라면 목록의 다이제스트와 각 플랫폼 이미지의 다이제스트도 구분합니다. [Docker의 원본 표](https://github.com/docker/build-push-action/blob/10e90e3645eae34f1e60eeb005ba3a3d33f178e8/README.md#outputs) · [Apache 2.0과 저작권 고지](/img/development-notes/docker-build-outputs-Apache-2.0.txt)*

## 컨테이너 안에서 확인할 것

예시 앱은 빌드할 때 받은 릴리스 번호를 번들에 넣고 `/version`에서 반환합니다. 레지스트리의 B 이미지를 동일한 실행 명령으로 띄워 그 경로를 호출했는데 이미 `r17`이 나온다면, 원인을 찾을 곳은 파이프라인 앞쪽입니다. 빌드 단계에 넘긴 값, 최종 단계로 복사한 산출물, 컨테이너의 시작 명령을 확인합니다. Next.js든 NestJS든 개발 모드가 아닌 배포할 이미지 자체로 확인해야 이 차이를 발견할 수 있습니다.

반대로 B 이미지가 로컬에서는 `r18`이고 서비스도 리비전 18을 선택했다면 실행 중인 태스크를 봅니다. 새 태스크가 로그를 남기기 전에 멈췄다면 이미지 가져오기·비밀값 주입·실행 권한을 먼저 봅니다. 앱은 시작됐는데 대상 그룹이 비정상이라면 수신 포트와 준비 상태 경로에 직접 요청해 예상 코드가 나오는지 확인합니다. 이미지를 올리는 CI 역할과 컨테이너를 시작하는 태스크 실행 역할의 실패 지점은 다릅니다.

## 어느 시점의 응답인가

롤링 교체 중에는 정상 태스크에 구버전과 신버전이 함께 존재할 수 있습니다. 새 태스크 하나에서 `r18`을 확인한 시각과 서비스가 교체를 마친 시각을 구분합니다. 교체가 끝났는데도 외부에서만 `r17`이 보인다면 그때는 요청한 호스트의 리스너 규칙, 캐시, 실제 목적지를 따라갑니다. **릴리스 번호를 응답에서 읽은 위치와 시간**까지 기록해야 다음 배포에서도 같은 판정을 할 수 있습니다. [ECS 롤링 배포](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)

## 함께 읽은 글

- **Next.js 이미지와 실행 환경**  [Next.js 1편 · ECR과 이미지](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-1-4-6216e58dcb89) · [Next.js 3편 · Fargate 구성](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-3-4-1b200b961502) · [Next.js 4편 · 운영 Dockerfile](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-4-4-94713de71df1)
- **CI 자격 증명**  [Next.js 2편 · 워크플로 인증](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-2-4-36caa082676a)
- **NestJS 이미지와 배포 운영**  [운영 컨테이너 체크리스트 · 미리보기](https://levelup.gitconnected.com/12-docker-best-practices-every-developer-should-follow-in-production-fdadd3976f4a) · [NestJS의 로컬·운영 실행 환경](https://medium.com/@silverskytechnology/from-local-to-production-dockerizing-a-nestjs-api-e7d35ea2542d) · [NestJS 1편 · 이미지 업로드 · 미리보기](https://towardsaws.com/deploying-nestjs-app-a-step-by-step-guide-from-dockerization-to-aws-ecs-with-ecr-fargate-07fbe7c3f8c3) · [NestJS 2편 · ECS 실행 · 미리보기](https://towardsaws.com/mastering-nestjs-deployment-on-aws-ecs-docker-ecr-and-ci-cd-explained-part-2-4d40865428ab) · [NestJS 3편 · 배포 파이프라인 · 미리보기](https://towardsaws.com/mastering-nestjs-deployment-on-aws-ecs-docker-ecr-and-ci-cd-explained-part-3-e82aa5340e62)
