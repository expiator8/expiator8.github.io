---
slug: ecs-deployment-health
title: "ECS에서 새 이미지가 트래픽을 받기까지"
date: 2026-05-29
description: "ECR에 새 이미지가 있는데도 운영에서 이전 버전이 응답할 때, 다이제스트에서 태스크 정의 리비전, 서비스 배포, 대상 그룹, 실제 요청까지 차례로 대조해 처음 어긋난 지점을 찾습니다."
categories: [Software]
tags: [AWS]
aliases: ["/p/container-from-build-to-service/"]
---

전시 일정 API를 ECS로 운영한다고 합시다. 운영 서버의 `GET /version`이 `r18`을 돌려줘야 하는데 계속 `r17`이 나옵니다. 컨테이너 이미지는 ECR(AWS의 이미지 저장소)에 올라가 있고 CI 작업도 성공했습니다. 배포는 어디까지 진행된 걸까요? 이미지 저장, 태스크 실행, 요청 전달은 각각 다른 곳에 기록을 남깁니다. 그래서 이미지를 다시 푸시하기 전에 그 기록을 이미지에서 요청 쪽으로 차례로 이어 봅니다. 이미지 다이제스트, 태스크 정의 리비전, 서비스 배포, 실행 중인 태스크, 대상 그룹, 실제 요청 순서입니다.

## 실행할 버전 특정하기

먼저 ECS가 실행하려는 것이 정확히 어느 이미지인지 특정합니다. ECR은 이미지를 보관할 뿐입니다. 실행 방법은 ECS의 태스크 정의(task definition)에 적습니다. 여기에는 이미지, 실행 명령, CPU와 메모리, 역할, 로그 설정이 들어갑니다. 같은 이름(패밀리)으로 다시 등록할 때마다 번호가 하나 올라간 새 리비전이 생깁니다.

이미지는 다이제스트(digest)로 기록해 둡니다. 다이제스트는 이미지 내용으로 계산한 고유 식별자라서, 나중에 태그가 다른 이미지로 옮겨져도 어느 이미지를 배포했는지 대조할 수 있습니다. 같은 태그를 계속 덮어쓰는 팀이라면 태그만 비교해서는 두 빌드를 구분할 수 없으므로 다이제스트로 비교합니다. [ECS 태스크 정의의 항목](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definition_parameters.html)

![Docker 빌드 액션의 출력 표. imageid는 이미지 ID, digest는 이미지 다이제스트, metadata는 빌드 결과 메타데이터다.](/img/development-notes/docker-build-outputs.png)

*Docker의 build-push-action 설명서에서 출력 표를 직접 캡처했습니다. 레지스트리에 푸시한 배포 후보는 두 번째 행의 digest로 기록합니다. 그다음 서비스가 같은 레지스트리 참조를 골랐는지 대조합니다. 멀티플랫폼 이미지라면 여러 플랫폼을 묶은 목록의 다이제스트와 각 플랫폼 이미지의 다이제스트도 구분합니다. [Docker의 원본 표](https://github.com/docker/build-push-action/blob/10e90e3645eae34f1e60eeb005ba3a3d33f178e8/README.md#outputs) · [Apache 2.0과 저작권 고지](/img/development-notes/docker-build-outputs-Apache-2.0.txt)*

상시 웹 서버는 ECS 서비스가 맡습니다. 서비스는 지정한 수만큼 태스크가 실행되도록 유지합니다. 새 정의를 등록했다면 서비스의 배포가 그 리비전을 실제로 가리키는지 봅니다. 반면 한 번 돌고 끝나는 변환 작업이라면 서비스를 만들지 않고 태스크를 한 번만 실행해 종료 결과를 받을 수 있습니다. 이런 프로그램을 상시 서비스에 넣으면 정상 종료해도 ECS가 빈자리를 채우려고 태스크를 계속 다시 띄웁니다.

## 다이제스트에서 요청까지 따라가기

이 경로 가운데 네 지점의 기대값과 관측값을 표로 놓고, 처음 어긋나는 곳을 찾습니다. 아래 표의 A, B와 리비전 번호는 진단을 설명하기 위한 가상 값입니다.

| 확인 지점 | 이번 배포의 기대값 | 예시 관측값 |
| --- | --- | --- |
| CI가 ECR에 올린 이미지 | 다이제스트 B | B |
| 서비스 배포가 선택한 태스크 정의 | 리비전 42, 이미지 B | 리비전 41, 이미지 A |
| 정상 상태인 태스크의 이미지 | B | A |
| 사용자 요청의 응답 | r18 | r17 |

이 예에서 처음 어긋나는 지점은 두 번째 행입니다. 이미지 업로드는 이미 성공했으므로, 같은 이미지를 다시 만들어 올려도 서비스가 가리키는 리비전은 바뀌지 않습니다. 대신 ECS 서비스 이벤트와 CI의 배포 로그에서 세 가지를 확인합니다. 배포 작업이 실제로 서비스를 갱신했는지, 올바른 서비스와 리비전을 골랐는지, 시작된 배포가 실패해 이전 상태로 돌아갔는지입니다.

마지막 경우는 롤링 배포의 배포 회로 차단기(deployment circuit breaker)가 동작한 결과일 수 있습니다. 회로 차단기와 자동 롤백을 켜 두면, 새 배포가 안정 상태에 이르지 못할 때 직전에 완료된 배포로 돌아갈 수 있습니다. 다만 첫 배포처럼 돌아갈 완료 이력이 없으면, 실패 원인을 해결한 리비전을 새로 배포해야 합니다. 어느 쪽이든 새 태스크가 안정 상태에 이르지 못한 이유는 아래 ‘실행 중인 태스크와 요청을 받을 준비가 된 태스크’에서 다루는 중지 사유와 대상 그룹 상태로 찾습니다. [ECS 배포 회로 차단기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)

## 컨테이너 안에서 확인할 것

표의 예와 달리 서비스가 리비전 42와 이미지 B를 가리키는데도 `r17`이 나온다면, 이미지 B를 직접 띄워 원인이 이미지 안에 있는지 배포 단계에 있는지 가립니다. 예시 API는 빌드할 때 받은 릴리스 번호를 번들에 넣고 `/version`에서 그 값을 반환합니다. 레지스트리의 B 이미지를 운영과 같은 실행 명령으로 띄우고 그 경로를 호출합니다. 여기서 이미 `r17`이 나온다면 원인은 파이프라인 앞쪽, 즉 이미지를 만드는 과정에 있습니다. 빌드 단계에 넘긴 값, 최종 단계로 복사한 산출물, 컨테이너의 시작 명령을 확인합니다. 어떤 프레임워크든 개발 모드로 띄워서는 이 차이가 보이지 않습니다. 배포할 이미지 그 자체로 확인해야 합니다.

## 실행 중인 태스크와 요청을 받을 준비가 된 태스크

B 이미지를 로컬에서 띄우면 `r18`이 나오고 서비스도 리비전 42를 골랐다면, 실행 중인 태스크를 봅니다. 새 태스크가 앱 로그를 남기기도 전에 멈췄다면 태스크의 중지 사유를 보고 이미지 가져오기, 비밀값 주입, 실행 권한을 먼저 확인합니다. 권한 문제도 단계마다 다릅니다. 이미지를 올리는 CI 역할과 컨테이너를 시작하는 태스크 실행 역할은 서로 다른 지점에서 실패합니다.

태스크가 실행 중이라고 해서 요청을 받을 준비가 된 것은 아닙니다. 예시 API가 시작하면서 검색 색인을 읽는다고 합시다. 프로세스가 떴어도 색인을 열기 전에는 조회를 처리할 수 없습니다. 그래서 준비 상태를 알려 주는 HTTP 경로를 정하고, 로드 밸런서의 대상 그룹(target group)이 그 경로와 실제 리스닝 포트로 상태 확인 요청을 보내게 합니다. 대상 그룹이 태스크를 비정상으로 판정했다면 먼저 상태 사유를 보고 응답 코드 불일치인지 응답 시간 초과인지 구별합니다. 그다음 앱이 요청을 받는 포트와 준비 상태 경로에 직접 요청해 기대한 응답 코드가 나오는지 봅니다. [Application Load Balancer 상태 확인](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

![AWS 대상 상태 사유 원표에서 발췌한 두 행. Target.ResponseCodeMismatch는 응답 코드 불일치, Target.Timeout은 요청 시간 초과다.](/img/development-notes/aws-alb-health-reasons.png)

*AWS 문서 표에서 두 행을 발췌했습니다. 응답 코드 불일치라면 어떤 HTTP 코드가 돌아왔는지부터 봅니다. 준비 경로가 로그인 화면으로 넘기며 302를 보냈을 수도 있습니다. 시간 초과라면 제한 시간 안에 응답을 끝냈는지, 대상 포트까지 연결되는지를 봅니다. [AWS의 상태 사유 원표](https://github.com/awsdocs/elb-application-load-balancers-user-guide/blob/01a945e0dc61cc3ae8b50f9dc764c95502baf9f5/doc_source/target-group-health-checks.md#health-check-reason-codes) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)*

## 어느 시점의 응답인가

롤링 교체 중에는 정상 상태인 태스크 중에도 구버전과 신버전이 섞여 있을 수 있습니다. 그래서 새 태스크 하나에서 `r18`을 확인한 시각과 서비스가 교체를 마친 시각을 구분합니다. 교체가 끝났는데도 외부에서만 `r17`이 보인다면, 요청한 호스트에 적용되는 리스너 규칙, 캐시, 요청이 실제로 도착한 목적지를 따라갑니다. **릴리스 번호를 응답에서 읽은 위치와 시각**까지 기록해 두어야 다음 배포에서도 같은 기준으로 판정할 수 있습니다. [ECS 롤링 배포](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)

## 현상별로 다음에 볼 기록

지금까지 본 현상별로 다음에 확인할 기록을 모으면 아래와 같습니다.

| 보이는 현상 | 다음에 확인할 기록 |
| --- | --- |
| 새 이미지가 있지만 새 태스크가 없음 | 서비스가 선택한 태스크 정의와 배포 이벤트 |
| 태스크가 앱 로그를 남기기 전에 종료됨 | 태스크의 중지 사유, 이미지 가져오기와 설정 주입 결과 |
| 새 태스크가 실행 중인데 요청에 실패함 | 대상 그룹의 상태 사유, 앱의 준비 상태 응답, 리스너의 대상 그룹 |
| 구버전이 계속 응답함 | 새 배포의 진행·실패·롤백 상태와 요청이 도착한 서비스 버전 |

정리하면, 이미지가 레지스트리에 올라간 순간에는 아직 배포된 버전이 아닙니다. 새 이미지가 트래픽을 받는다고 말하려면 세 기록이 모두 맞아야 합니다. 서비스가 그 이미지를 담은 새 리비전으로 교체를 마치고, 그 태스크가 대상 그룹에서 정상으로 판정되고, 실제 요청이 그 태스크에서 응답을 받아야 합니다.

## 함께 읽은 글

- **Next.js 이미지와 실행 환경**  [Next.js 1편 · ECR과 이미지](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-1-4-6216e58dcb89) · [Next.js 3편 · Fargate 구성](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-3-4-1b200b961502) · [Next.js 4편 · 운영 Dockerfile](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-4-4-94713de71df1)
- **CI 자격 증명**  [Next.js 2편 · 워크플로 인증](https://levelup.gitconnected.com/fully-automated-nextjs-builds-deployments-github-aws-ecr-fargate-service-ecs-part-2-4-36caa082676a)
- **NestJS 이미지와 배포 운영**  [운영 컨테이너 체크리스트 · 미리보기](https://levelup.gitconnected.com/12-docker-best-practices-every-developer-should-follow-in-production-fdadd3976f4a) · [NestJS의 로컬·운영 실행 환경](https://medium.com/@silverskytechnology/from-local-to-production-dockerizing-a-nestjs-api-e7d35ea2542d) · [NestJS 1편 · 이미지 업로드 · 미리보기](https://towardsaws.com/deploying-nestjs-app-a-step-by-step-guide-from-dockerization-to-aws-ecs-with-ecr-fargate-07fbe7c3f8c3) · [NestJS 2편 · ECS 실행 · 미리보기](https://towardsaws.com/mastering-nestjs-deployment-on-aws-ecs-docker-ecr-and-ci-cd-explained-part-2-4d40865428ab) · [NestJS 3편 · 배포 파이프라인 · 미리보기](https://towardsaws.com/mastering-nestjs-deployment-on-aws-ecs-docker-ecr-and-ci-cd-explained-part-3-e82aa5340e62)
