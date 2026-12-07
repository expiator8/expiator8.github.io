---
slug: vpc-traffic-paths
title: "VPC에서 패킷이 멈춘 구간 찾기"
date: 2026-05-11
description: "사설 서브넷에서 컨테이너 이미지를 받는 과정을 따라가며 주소, 라우팅, 보안 그룹을 구분합니다."
categories: [Software]
tags: [AWS]
---

사설 서브넷의 컨테이너가 이미지를 받지 못했습니다. 같은 서브넷에 있는 데이터베이스에는 연결됩니다. 두 요청이 첫 번째 네트워크 인터페이스를 공유하더라도 목적지와 경로는 다릅니다. 이럴 때는 실패한 요청 한 건의 출발지, 목적지 이름, 포트를 적어 놓고 따라가면 됩니다.

## 주소와 경로를 따로 계산하기

IPv4에서 `/27`은 앞의 27비트가 고정된 주소 범위입니다. 남은 5비트로 32개 주소를 표현합니다. 일반적인 AWS IPv4 서브넷은 이 가운데 앞 네 개와 마지막 한 개를 예약하므로 리소스에 할당할 수 있는 주소는 27개입니다. Fargate 태스크가 하나씩 네트워크 인터페이스를 받는다면 새 버전과 구버전이 함께 뜨는 배포 시점의 주소 수도 계산해야 합니다. [AWS의 서브넷 주소 계산](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)

서브넷이 목적지까지 어떻게 나가는지는 연결된 라우팅 테이블에서 확인합니다. 예를 들어 공인 IPv4 주소가 없는 태스크는 퍼블릭 NAT 게이트웨이를 거쳐 인터넷의 서버로 접속할 수 있습니다. 반면 같은 VPC 안의 인터페이스 엔드포인트로 가는 요청은 사설 IP로 도착합니다. 엔드포인트의 보안 그룹이 태스크에서 오는 HTTPS 연결을 허용하는지도 확인해야 합니다.

![AWS 참조 구성도. 외부 요청은 중앙의 로드 밸런서에서 사설 서브넷의 ECS 호스트로 들어가고, 호스트의 외부 요청은 각 가용 영역의 NAT 게이트웨이로 나간다.](/img/development-notes/aws-vpc-nat-inbound-routes.png)

*AWS의 EC2 기반 ECS 예시입니다. 컨테이너가 외부 이미지를 받는 경로는 아래쪽 호스트에서 시작해 같은 가용 영역의 NAT로 올라갑니다. 사용자가 보낸 요청은 가운데 로드 밸런서에서 호스트로 내려옵니다. 웹 요청이 성공해도 이미지 다운로드 경로는 따로 확인해야 합니다. [AWS 원본 도식](https://github.com/aws-samples/ecs-refarch-cloudformation/blob/a257e226b33bd9d2a721e5afd9d7e8b66dbacfdc/images/architecture-overview.png) · [Apache 2.0과 저작권 고지](/img/development-notes/aws-reference-architectures-Apache-2.0.txt)*

## 이미지 한 장에 목적지가 여럿인 이유

ECR에 저장한 사설 이미지를 Linux Fargate 1.4.0 이상에서 인터넷 경로 없이 받는 경우를 생각해 봅니다.

| 요청 | 확인할 곳 |
| --- | --- |
| 레지스트리 인증과 API 호출 | ECR API 인터페이스 엔드포인트와 사설 DNS 해석 |
| 이미지 매니페스트 조회 | ECR Docker 레지스트리 인터페이스 엔드포인트의 HTTPS 접근 |
| 이미지 레이어 다운로드 | S3 게이트웨이 엔드포인트와 태스크 서브넷의 라우팅 테이블 연결 |
| 시작 로그 전송 | `awslogs`를 쓸 때 CloudWatch Logs 엔드포인트로 가는 경로와 로그 쓰기 권한 |

매니페스트를 읽은 뒤 레이어 다운로드에서 멈춘다면 첫 두 경로는 이미 일을 한 셈입니다. 그때는 S3 경로와 엔드포인트 정책부터 봅니다. DNS 응답도 연결도 정상인데 접근 거부 응답을 받았다면 태스크 실행 역할까지 확인합니다. [ECR의 VPC 엔드포인트 구성](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)
