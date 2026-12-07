---
slug: route53-dns-delegation
title: "Route 53으로 DNS를 옮길 때 네임서버를 마지막에 바꾸는 이유"
date: 2026-12-03
description: "웹과 메일을 같은 도메인에서 운영할 때 새 권한 서버의 응답을 먼저 확인하고 위임을 전환하는 순서입니다."
categories: [Software]
tags: [AWS]
---

웹사이트 주소는 잘 열리는데 같은 도메인의 메일만 받지 못할 수 있습니다. 웹 주소를 찾는 레코드와 메일을 받을 서버를 알려 주는 MX 레코드는 따로 있기 때문입니다. DNS 제공자를 옮길 때는 브라우저로 한 페이지를 열어 본 것만으로 전환을 마치기 어렵습니다.

## 새 서버에 먼저 물어보기

Route 53에서 퍼블릭 호스팅 영역을 하나 만들면 그 영역을 담당하는 네임서버가 배정됩니다. 이 시점에도 인터넷의 질의는 기존 위임을 따라갑니다. 이 시간을 이용해 새 영역을 준비합니다.

1. 기존 DNS의 레코드를 목록으로 만듭니다. 웹의 A·AAAA·CNAME, 메일의 MX와 발신 인증에 쓰는 TXT·CNAME, 인증서 검증용 레코드, 위임된 하위 도메인을 함께 살펴봅니다.
2. 새 영역에 필요한 레코드를 만듭니다. 새 영역 자체의 NS와 SOA는 Route 53이 부여한 값을 유지합니다.
3. 새 권한 서버를 지정해 필요한 이름과 레코드 유형을 직접 질의합니다. 예를 들어 `dig @<새-네임서버> example.org MX`의 응답에 기대하는 메일 교환기와 우선순위가 있어야 합니다. 기존 서버에도 같은 종류로 물어보면 빠진 레코드를 발견하기 쉽습니다.
4. 기존 TTL과 위임 캐시가 남는 시간을 반영해 전환 시점을 잡고, 등록기관에서 도메인의 네임서버를 바꿉니다. DNSSEC 서명 중이었다면 부모 영역의 DS 레코드와 새 서명 키를 별도 전환 절차에 맞춥니다. [Route 53으로 기존 도메인 이전하기](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/migrate-dns-domain-in-use.html)

## 질의하는 위치가 결과를 바꿉니다

![BIND 안내서의 DNS 질의 경로. 브라우저와 기기의 캐시를 지난 질의가 재귀 리졸버로 가고, 필요한 경우 루트·최상위 도메인·도메인의 권한 서버를 따라간다.](/img/development-notes/isc-dns-resolution.png)

*오른쪽의 1·2·3은 이전 답이 남을 수 있는 캐시입니다. 왼쪽 6은 해당 도메인의 권한 서버입니다. 새 서버를 지정한 질의와 평소 쓰는 리졸버에 보낸 질의의 답이 다르면, 각각 그림의 어느 곳에서 받은 값인지 먼저 구분합니다. [Internet Systems Consortium의 편집 원본](https://github.com/isc-projects/bind9/blob/9e36aa929eb00b752def6f15257c7d17b0d5d29d/doc/arm/name-resolution.dia) · [MPL 2.0](/img/development-notes/isc-dns-resolution-MPL-2.0.txt)*

새 권한 서버의 응답은 **새 영역에 어떤 데이터가 들어 있는지** 알려 줍니다. 일반 DNS 리졸버의 응답은 **사용자가 지금 어느 값을 받을 수 있는지** 알려 줍니다. 위임을 바꾼 직후에는 기존 위임이나 레코드를 캐시한 리졸버가 남아 있을 수 있습니다. 이미 캐시된 값에는 나중에 낮춘 TTL이 소급 적용되지 않습니다. 이전 영역도 유지해 두어야 어느 쪽에 물어도 필요한 답을 받을 수 있습니다. [DNS 설정 변경과 캐시](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/troubleshooting-new-dns-settings-not-in-effect.html)

마지막으로 HTTPS와 메일 수신을 각각 확인합니다. 예를 들어 웹을 CloudFront에 연결했다면 공개 이름이 해석된 다음에도 배포의 대체 도메인 이름과 인증서가 일치해야 합니다. 메일은 수신 서버까지 도착하는지 따로 시험합니다. 두 확인은 같은 도메인에서 서로 다른 경로를 검사합니다. [CloudFront의 도메인과 TLS 인증서 요건](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html)
