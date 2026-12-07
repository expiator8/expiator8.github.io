---
slug: ecs-deployment-health
title: "ECS에서 새 이미지가 트래픽을 받기까지"
date: 2026-05-29
description: "이미지를 올린 뒤에도 이전 버전이 응답하는 이유를 태스크 정의, 서비스, 로드 밸런서 순서로 살펴봅니다."
categories: [Software]
tags: [AWS]
---

컨테이너 이미지를 ECR에 올리는 데 성공했는데 웹 요청에는 이전 버전이 응답합니다. 어디까지 배포된 걸까요? 이미지 저장, 태스크 실행, 요청 전달은 각각 다른 기록을 남깁니다.

## 실행할 버전 특정하기

ECR은 이미지를 보관합니다. ECS의 태스크 정의에는 이미지, 실행 명령, CPU와 메모리, 역할, 로그 설정이 들어갑니다. 같은 패밀리에 정의를 다시 등록하면 새 리비전이 생깁니다. 이미지의 다이제스트를 기록하면 태그가 나중에 옮겨져도 어느 이미지를 배포했는지 대조할 수 있습니다. [ECS 태스크 정의의 항목](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definition_parameters.html)

상시 웹 서버는 ECS 서비스가 지정한 수의 태스크를 유지합니다. 새 정의를 등록했다면 서비스의 배포가 그 리비전을 실제로 참조하는지 봅니다. 일회성 변환 작업에는 별도의 서비스 없이 태스크를 한 번 실행하고 종료 결과를 받을 수도 있습니다. 종료가 정상인 프로그램을 상시 서비스에 넣으면 ECS가 종료된 자리를 계속 채웁니다.

## 실행 중인 태스크와 요청을 받을 준비가 된 태스크

예를 들어 전시 일정 API가 시작하면서 검색 색인을 읽는다고 합시다. 프로세스가 떴어도 색인을 열기 전에는 조회를 처리할 수 없습니다. 준비 상태를 나타내는 HTTP 경로를 정하고, 로드 밸런서 대상 그룹이 그 경로와 실제 리스닝 포트로 요청하도록 합니다. 대상이 비정상이면 상태 사유에서 응답 코드 불일치와 응답 시간 초과를 구별할 수 있습니다. [Application Load Balancer 상태 확인](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

| 보이는 현상 | 다음에 확인할 기록 |
| --- | --- |
| 새 이미지가 있지만 새 태스크가 없음 | 서비스가 선택한 태스크 정의와 배포 이벤트 |
| 태스크가 앱 로그를 남기기 전에 종료됨 | 태스크의 중지 사유, 이미지 가져오기와 설정 주입 결과 |
| 새 태스크가 실행 중인데 요청에 실패함 | 대상 그룹의 상태 사유, 앱의 준비 상태 응답, 리스너의 대상 그룹 |
| 구버전이 계속 응답함 | 새 배포의 진행·실패·롤백 상태와 요청이 도착한 서비스 버전 |

![AWS 대상 상태 사유 원표에서 발췌한 두 행. Target.ResponseCodeMismatch는 응답 코드 불일치, Target.Timeout은 요청 시간 초과다.](/img/development-notes/aws-alb-health-reasons.png)

*AWS 문서 표에서 두 행을 발췌했습니다. 위 사유에서는 어떤 HTTP 코드가 돌아왔는지부터 봅니다. 준비 경로가 로그인 화면으로 넘겨 302를 보냈을 수도 있습니다. 아래 사유에서는 제한 시간 안에 응답을 끝냈는지, 대상 포트까지 연결되는지를 봅니다. [AWS의 상태 사유 원표](https://github.com/awsdocs/elb-application-load-balancers-user-guide/blob/01a945e0dc61cc3ae8b50f9dc764c95502baf9f5/doc_source/target-group-health-checks.md#health-check-reason-codes) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)*

롤링 배포에서 회로 차단기와 자동 롤백을 켜면 새 배포가 안정 상태에 이르지 못할 때 직전의 완료된 배포로 돌아갈 수 있습니다. 첫 배포처럼 돌아갈 완료 이력이 없는 경우에는 실패 원인을 해결한 리비전을 배포해야 합니다. [ECS 배포 회로 차단기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)
