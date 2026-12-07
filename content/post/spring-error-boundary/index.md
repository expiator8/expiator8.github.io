---
slug: spring-error-boundary
title: "Spring 서비스의 실패는 어느 계층에서 다룰까?"
date: 2026-09-07
description: "오류 복구, 업무 규칙, 데이터 접근, HTTP 응답 변환을 나누는 예시입니다."
categories: [Software]
tags: [개발 노트]
---

도서 대출 창구 화면에 ‘요청을 처리할 수 없습니다’라는 알림이 떴습니다. 사서는 같은 요청을 다시 보내도 될까요, 아니면 그 책을 다음 이용자에게 넘겨야 할까요? 응답에는 예외를 어디서 잡았는지보다 **실패 뒤에 어떤 사실이 확정됐고, 이용자가 이제 무엇을 해도 되는지**가 남아야 합니다.

## 같은 대출 요청, 다른 결과

같은 대출 요청이라도 저장 단계에서 무슨 일이 있었느냐에 따라 클라이언트에게 줄 결과가 달라집니다. 아래 표는 예시 API의 계약이며, 경로는 모두 `POST /copies/42/loans`입니다. 경로의 copy는 도서관이 가진 책 한 권 한 권, 즉 소장본을 뜻합니다. 사용자 정보는 이미 신뢰할 수 있게 확인했고, 소장본 한 권에는 진행 중인 대출(활성 대출)이 최대 하나라고 가정합니다.

| 저장 단계에서 확인한 사실 | 클라이언트에게 줄 결과 | 다음 행동 |
| --- | --- | --- |
| 활성 대출이 생겼고 커밋이 성공함 | 201, 새 대출 식별자 | 생성한 대출을 표시 |
| 기존 활성 대출 때문에 새 대출을 만들 수 없음 | 409, 소장본이 이미 대출 중이라는 업무 오류 | 대출 가능 목록을 새로 확인 |
| DB 연결을 확보하지 못해 저장을 시작하지 못함 | 503, 일시적으로 이용할 수 없음 | 잠시 후 같은 요청 재시도 가능 |

실패를 엉뚱한 계층에서 뭉뚱그리면 이 구분이 사라집니다. 저장소 코드가 모든 예외를 잡아 빈 결과를 돌려주면, 세 번째 경우인 연결 실패가 ‘그 책이 없다’는 뜻으로 바뀔 수 있습니다. 같은 실수로 체육관 예약 화면이 매진과 장애를 구분하지 못하게 된 예는 [빈 목록 응답 하나가 두 사실을 뜻하게 된 사례](/p/engineering-workflows-field-notes/)에서 다뤘습니다. 반대로 409로 끝낼 수 있는 업무 충돌까지 내부 오류로 보내면 사용자는 기다리기만 합니다.

DB 연결이 **커밋 요청 직후** 끊긴 경우는 세 번째 행과 다릅니다. 이때는 서버도 대출이 저장됐는지 모를 수 있습니다. 같은 요청이 이미 처리됐는지 조회하거나 중복 실행을 막는 수단이 없다면, ‘다시 눌러도 안전하다’고 약속할 수 없습니다.

## 예외를 변환하는 두 지점

예외는 대출 규칙을 다루는 코드와 HTTP 경계, 두 지점에서 변환합니다. 먼저 대출 규칙 코드는 다른 이용자가 이미 빌린 상태를 일관된 업무 결과로 만듭니다. 그런데 두 대출 요청이 거의 동시에 들어오면 [소장본마다 활성 대출을 하나로 제한하는 DB 제약](/p/relational-design-reading-notes/)이 먼저 충돌을 발견할 수도 있습니다. 이때는 알려진 ‘활성 대출은 하나’ 제약이 실제로 위반됐을 때만 같은 업무 결과로 바꿉니다. 다른 무결성 오류나 연결 장애까지 업무 충돌로 바꾸면 원래 원인과 복구 방법을 잃습니다.

예외를 바꿀 때 원인을 어떻게 남길지도 정해야 합니다. HabibWahid는 [Java 예외 처리에서 오류를 숨기는 실수를 다룬 글](https://blog.stackademic.com/99-of-java-developers-get-exception-handling-wrong-heres-what-senior-devs-do-instead-0377133e06cd)에서 예외를 감쌀 때 원래 원인을 함께 남기라고 합니다. 예상할 수 있는 실패는 코드가 있는 결과값으로 돌려주는 방법도 있습니다. 소장본 42가 이미 대출 중이라면, 규칙 검사와 DB 제약 중 어디서 발견하든 같은 결과인 `CopyOnLoan`으로 표현할 수 있습니다.

반면 연결 풀에서 시간 초과가 났다면 원인 예외와 실패한 작업을 진단 기록에 남깁니다. 그러면 사서에게 드라이버 내부 정보를 보여 주지 않으면서도, 운영자는 ‘커밋 전에 연결을 얻지 못한 경우’와 ‘커밋한 뒤 응답을 받지 못한 경우’를 구별할 수 있습니다.

두 번째 지점인 HTTP 경계에서는 이 업무 결과를 상태 코드와 응답 본문으로 바꿉니다. Spring MVC에서는 `@ExceptionHandler`를 개별 컨트롤러에 두거나, 여러 컨트롤러에 공통으로 적용하는 `@ControllerAdvice`에 둘 수 있습니다. RFC 9457의 문제 세부 정보(problem details) 형식을 쓰면 클라이언트가 파싱할 안정된 유형(`type`)과 사람이 읽을 제목(`title`)을 나눠 담을 수 있습니다. 아래는 409 응답 본문의 예시입니다. [Spring MVC 예외 처리](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-exceptionhandler.html) · [HTTP 문제 세부 정보 형식](https://www.rfc-editor.org/rfc/rfc9457)

```json
{
  "type": "https://library.example/problems/copy-on-loan",
  "title": "이미 대출 중인 소장본입니다.",
  "status": 409
}
```

저장소에 무엇을 어떻게 묻느냐에 따라서도 실패의 모양이 바뀝니다. [Spring Data JPA의 전체 조회 비용을 다룬 글](https://blog.stackademic.com/junior-devs-use-jparepository-senior-devs-use-these-6-data-access-patterns-instead-d743ecfe21e5)에는 전체 목록 조회가 작은 개발 데이터에서는 통과했다가 큰 운영 데이터에서 메모리를 소모한 사례가 나옵니다. 이 대출 요청이 DB에 물어야 할 것은 ‘소장본 42에 활성 대출이 있는가’ 하나입니다. 그런데 전체 대출 목록을 가져와 애플리케이션에서 찾으면, 데이터가 커질 때 409로 끝나야 할 업무 충돌 확인이 시간 초과로 바뀔 수 있습니다.

### 대출은 됐는데 영수증 메일만 실패했다면

영수증을 나중에 보내도 되는 계약이라면, 메일 발송 서비스가 점검 중이어도 이미 확정된 대출은 유효합니다. [Spring 서비스의 계층 분리를 다룬 글](https://blog.stackademic.com/junior-devs-use-service-senior-devs-use-these-6-spring-boot-layering-patterns-instead-e36074e1999b)에서도 외부 제공자의 실패는 어댑터에서 해석하고, 유스케이스에는 업무상 필요한 결과만 전달합니다. 이때 사서에게 대출을 다시 접수하라는 오류를 보여 주면, 두 번째 요청은 ‘이미 대출 중’이 되고 이용자는 첫 번째 대출이 성공했는지 알기 어렵습니다.

영수증을 결국 보내야 한다면, 대출 기록과 ‘영수증을 보내야 한다’는 작업 기록을 한 트랜잭션에 함께 저장합니다. 그리고 발송 담당 작업이 그 기록을 읽어 메일을 보내게 합니다(아웃박스 패턴, outbox pattern). 그러면 다시 시도할 대상은 영수증 발송 한 건입니다. 반대로 커밋 뒤에 실행되는 메모리상의 이벤트 리스너만 두면, 커밋과 리스너 실행 사이에 서버가 종료될 때 보내야 할 메일을 잃을 수 있습니다. 책임을 나누는 것에 더해, 어느 시점부터 그 일을 복구할 수 있는지도 정해야 합니다.

![Debezium 예제에서 주문·주문 항목·아웃박스가 같은 트랜잭션에 저장되고, 커밋된 이벤트는 Kafka를 거쳐 배송 서비스로 전달되는 그림](/img/development-notes/debezium-outbox.webp)

*Debezium 예제 그림의 왼쪽 아래 점선은 주문과 발행할 이벤트를 함께 저장하는 트랜잭션입니다. 대출 예제에 대입하면 이 점선 안에 대출 기록과 영수증 발송 요청이 들어갑니다. 오른쪽 소비자가 같은 이벤트를 다시 받아도 메일이 두 번 가지 않게 하려면, 발송 쪽에서도 이벤트 ID를 확인해야 합니다. [Debezium 예제 원본](https://github.com/debezium/debezium-examples/blob/c0588b594e9b28d3300073e881a6717be18b7e2f/outbox/README.md#outbox-pattern) · [Apache 2.0](/img/development-notes/debezium-Apache-2.0.txt)*

## 테스트가 지나치기 쉬운 실패

이 경계는 대출 두 건을 차례로 보내는 검사만으로는 확인할 수 없으므로, 두 연결이 같은 소장본을 동시에 요청하는 검사를 따로 둡니다. 동시 요청 검사에서는 세 가지를 서로 대조합니다. 최종 활성 대출이 한 건인지, 성공한 요청이 한 건인지, 나머지 요청이 약속한 충돌 응답을 받았는지입니다. 연결 장애 검사에서는 대출 기록을 찾지 못한 경우와 다른 결과가 나오는지 확인합니다.

정리하면, 대출 요청의 실패는 업무 충돌, 일시적인 장애, 저장 여부를 알 수 없는 경우로 나눠 다뤄야 합니다. 각 계층이 이 구분을 지키며 예외를 변환하면, 저장소 기술을 바꾸더라도 사서가 다음에 무엇을 해야 하는지는 달라지지 않습니다.

## 함께 읽은 글

- **예외 처리와 책임 분리**  [Java의 예외 처리와 오류 은폐 · 저자 공유 전문](https://blog.stackademic.com/99-of-java-developers-get-exception-handling-wrong-heres-what-senior-devs-do-instead-0377133e06cd) · [큰 Spring 서비스의 책임 분리 · 저자 공유 전문](https://blog.stackademic.com/junior-devs-use-service-senior-devs-use-these-6-spring-boot-layering-patterns-instead-e36074e1999b) · [기본 CRUD 이후의 Spring 설계 질문 · 저자 공유 전문](https://blog.stackademic.com/stop-writing-crud-apis-5-advanced-spring-boot-patterns-that-impress-in-code-reviews-7a6ff72032d5)
- **저장소의 데이터 접근**  [Spring Data JPA 전체 조회의 비용 · 공개 미리보기](https://blog.stackademic.com/junior-devs-use-jparepository-senior-devs-use-these-6-data-access-patterns-instead-d743ecfe21e5)
