---
slug: spring-error-boundary
title: "Spring 서비스의 실패는 어느 계층에서 다룰까?"
date: 2026-09-07
description: "오류 복구, 업무 규칙, 데이터 접근, HTTP 응답 변환을 나누는 예시입니다."
categories: [Software]
tags: [개발 노트]
---

도서 대출 창구에서 ‘요청을 처리할 수 없습니다’라는 알림이 떴습니다. 사서는 다시 시도해도 될까요, 다음 이용자에게 책을 넘기면 될까요? 예외를 어디서 잡았는지보다 **실패 뒤에 어떤 사실이 확정됐고, 이용자가 무엇을 해도 되는지**가 응답에 남아야 합니다.

## 같은 대출 요청, 다른 결과

아래는 예시 API에서 정한 계약입니다. 경로는 모두 `POST /copies/42/loans`입니다. 신뢰할 수 있는 사용자 정보는 이미 확인했고, 한 실물에는 활성 대출이 최대 하나만 존재할 수 있습니다.

| 저장 단계에서 확인한 사실 | 클라이언트에게 줄 결과 | 다음 행동 |
| --- | --- | --- |
| 활성 대출이 생겼고 커밋이 성공함 | 201, 새 대출 식별자 | 생성한 대출을 표시 |
| 기존 활성 대출 때문에 새 대출을 만들 수 없음 | 409, 실물이 이미 대출 중이라는 업무 오류 | 대출 가능 목록을 새로 확인 |
| DB 연결을 확보하지 못해 저장을 시작하지 못함 | 503, 일시적으로 이용할 수 없음 | 잠시 후 같은 요청 재시도 가능 |

저장소에서 모든 예외를 잡아 빈 결과를 돌려주면 세 번째 경우가 ‘그 책이 없다’는 뜻으로 바뀔 수 있습니다. 반대로 409로 끝낼 수 있는 업무 충돌까지 내부 오류로 보내면 사용자는 기다리기만 합니다. DB 연결이 **커밋 요청 직후** 끊긴 경우는 세 번째 행과 다릅니다. 서버도 저장 여부를 모를 수 있으므로 동일 요청을 조회하거나 중복 실행을 막는 수단 없이 ‘다시 눌러도 안전하다’고 약속할 수 없습니다.

## 예외를 변환하는 두 지점

대출 규칙을 다루는 코드에서는 다른 이용자가 이미 빌린 상태를 일관된 업무 결과로 만듭니다. 거의 동시에 두 대출이 들어와 DB 제약에서 먼저 충돌을 발견할 수도 있습니다. 이 경우 알려진 ‘활성 대출은 하나’ 제약이 실제로 위반됐을 때만 같은 업무 결과로 바꿉니다. 다른 무결성 오류나 연결 장애까지 포괄하면 원인과 복구 방법을 잃습니다.

HTTP 경계에서는 이 업무 결과를 상태 코드와 응답 본문으로 변환합니다. Spring MVC의 `@ExceptionHandler`를 개별 컨트롤러나 `@ControllerAdvice`에 둘 수 있습니다. 문제 세부 정보를 제공하는 응답이라면 클라이언트가 파싱할 안정된 유형과 사람이 읽을 제목을 나눌 수 있습니다. 아래는 409 응답의 예시 본문입니다. [Spring MVC 예외 처리](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-exceptionhandler.html) · [HTTP 문제 세부 정보 형식](https://www.rfc-editor.org/rfc/rfc9457)

```json
{
  "type": "https://library.example/problems/copy-on-loan",
  "title": "이미 대출 중인 실물입니다.",
  "status": 409
}
```

저장소에서 답을 얻는 방법도 실패의 경계를 바꿉니다. JPA의 전체 목록 조회가 작은 개발 데이터에서는 통과했다가 큰 운영 데이터에서 메모리를 소모한 사례가 있습니다. 이 대출 요청이 물어야 할 것은 실물 42의 활성 대출 여부입니다. 전체 대출 목록을 가져와 애플리케이션에서 찾으면 데이터량이 커질 때 업무 충돌 확인이 시간 초과로 바뀔 수 있습니다.

## 테스트가 지나치기 쉬운 실패

두 번의 대출을 순서대로 보내는 검사와, 두 연결이 같은 실물을 동시에 요청하는 검사를 구분합니다. 두 번째 검사에서는 최종 활성 대출 수가 한 건인지, 성공한 요청이 한 건인지, 나머지 요청이 약속한 충돌 응답인지 서로 대조합니다. 연결 장애 검사는 대출 레코드를 찾지 못한 경우와 다른 결과가 나오는지 확인합니다. 이렇게 경계를 잡으면 저장소 기술을 바꾸더라도 사서가 다음에 무엇을 해야 하는지는 달라지지 않습니다.

## 함께 읽은 글

- **예외 처리와 책임 분리**  [Java의 예외 처리와 오류 은폐 · 미리보기](https://blog.stackademic.com/99-of-java-developers-get-exception-handling-wrong-heres-what-senior-devs-do-instead-0377133e06cd) · [큰 Spring 서비스의 책임 분리 · 미리보기](https://blog.stackademic.com/junior-devs-use-service-senior-devs-use-these-6-spring-boot-layering-patterns-instead-e36074e1999b) · [기본 CRUD 이후의 Spring 설계 질문 · 미리보기](https://blog.stackademic.com/stop-writing-crud-apis-5-advanced-spring-boot-patterns-that-impress-in-code-reviews-7a6ff72032d5)
- **저장소의 데이터 접근**  [Spring Data JPA 전체 조회의 비용 · 공개 미리보기](https://blog.stackademic.com/junior-devs-use-jparepository-senior-devs-use-these-6-data-access-patterns-instead-d743ecfe21e5)
