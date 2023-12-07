---
slug: spring-error-boundary
title: "Spring 서비스의 실패는 어느 계층에서 다룰까?"
date: 2026-09-07
description: "오류 복구, 업무 규칙, 데이터 접근, HTTP 응답 변환을 나누는 예시입니다."
categories: [Software]
tags: [개발 노트]
---

도서 대출을 요청했더니 서버에서 오류 응답이 돌아왔습니다. 이미 대출된 책이라 거절한 경우와 DB 연결이 끊긴 경우를 같은 문구로 돌려주면, 이용자도 운영자도 다음 행동을 고를 수 없습니다.

## 처리할 수 있는 위치에서 예외를 읽기

대출 규칙을 판단하는 코드는 ‘지금 빌릴 수 없음’을 설명할 수 있습니다. 연결이 끊겼다는 예외를 받은 저장소는 그 사유만으로 책이 없었다고 판단할 수 없습니다. 모든 예외를 포괄적으로 잡아 빈 결과로 바꾸면 두 경우가 합쳐집니다. Java 예외 처리 글의 공개 부분도 넓은 catch와 삼켜진 예외가 실패의 의미를 흐리는 사례에서 시작합니다. [Java의 예외 처리와 오류 은폐 · 미리보기](https://blog.stackademic.com/99-of-java-developers-get-exception-handling-wrong-heres-what-senior-devs-do-instead-0377133e06cd)

계층은 이런 판단이 어디에 있어야 하는지 알려 주어야 합니다. 서비스 클래스가 입력 해석, 대출 규칙, 응답 작성까지 모두 맡으면 규칙을 바꿔도 웹 의존성이 따라옵니다. 제안된 구조를 평가할 때에는 호출을 한 번 더 감싸는 것만으로 해결되는지보다, 예외가 원래 의미를 보존한 채 필요한 지점까지 도착하는지를 봅니다. [큰 Spring 서비스의 책임 분리 · 미리보기](https://blog.stackademic.com/junior-devs-use-service-senior-devs-use-these-6-spring-boot-layering-patterns-instead-e36074e1999b) · [기본 CRUD 이후의 Spring 설계 질문 · 미리보기](https://blog.stackademic.com/stop-writing-crud-apis-5-advanced-spring-boot-patterns-that-impress-in-code-reviews-7a6ff72032d5)

## 저장소에 무엇을 물을지 먼저 정하기

대출 확정과 검색 페이지는 같은 데이터를 보더라도 필요한 답이 다릅니다. 전자는 지금 이 책을 내줘도 되는지, 후자는 여러 책의 제목과 대출 가능 여부를 빠르게 표시할 수 있는지 묻습니다. 두 경로의 읽기 모양이 다르면 반환 타입이나 조회식도 달라질 수 있습니다. Spring Data JPA 저장소 패턴에 관한 저장 주소는 본문을 확인하지 못해 관련 원문 안내로 남깁니다. [Spring Data JPA의 데이터 접근 패턴 · 본문 미확인](https://blog.stackademic.com/junior-devs-use-jparepository-senior-devs-use-these-6-data-access-patterns-instead-d743ecfe21e5)
