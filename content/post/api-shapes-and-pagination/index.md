---
slug: api-shapes-and-pagination
title: "목록 API를 처음 쓰는 사람에게 무엇을 약속할까?"
date: 2026-09-07
description: "리소스 이름, 페이지 경계, 오류 응답, 큰 파일 업로드를 호출자의 입장에서 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

강연 자료 목록 API를 처음 사용하는 개발자가 원하는 것은 단순합니다. 무엇을 요청해야 첫 페이지를 받는지, 어떤 값을 보내야 다음 페이지로 가는지, 자료가 사라졌을 때 어떻게 해야 하는지 알고 싶습니다. API 사용 경험을 다룬 글은 좋은 설명과 예제가 이런 통합 시간을 줄이는 데서 출발합니다. [클라이언트가 쉽게 통합할 수 있는 API](https://javascript.plainenglish.io/design-your-api-like-a-senior-engineer-9db7da681a92)

## 페이지를 넘기면 어떤 데이터가 이어지는가

목록에 새 강연이 추가되는 동안 페이지 번호만 증가시키면 같은 자료가 다시 보이거나 일부가 빠질 수 있습니다. 커서 방식에서는 정렬 기준과 동점 해소 키를 함께 정하고 마지막 항목 이후부터 읽습니다. 개수 제한보다 한 건 더 읽어 다음 페이지 유무를 판단하는 NestJS 예시가 이 계약을 서버 쪽 조회까지 따라갑니다. 임의의 페이지로 바로 이동하는 기능이 중요한 화면은 오프셋의 사용성도 함께 고려합니다. [NestJS의 안정된 정렬과 커서](https://medium.com/@Modexa/pagination-in-nestjs-fast-pages-happy-users-812d8d457c7f) · [페이지 번호와 커서의 차이 · 미리보기](https://blog.stackademic.com/like-a-senior-api-pagination-101-5d0382c7d79c)

## 같은 요청을 두 번 보내도 되는가

자료 등록 버튼을 눌렀는데 응답이 유실되면 클라이언트는 같은 등록을 다시 보낼 수 있습니다. 이때 서버가 같은 의도를 알아볼 방법과, 오래된 편집 화면이 최신 내용을 덮어쓰지 않게 할 조건을 정의합니다. REST 설계 연재는 멱등성·ETag·필드 선택을 다룬 뒤 의존 서비스 실패까지 질문을 넓힙니다. 깊게 중첩된 JSON의 일부만 필요한 경우에도 어떤 정보를 항상 반환하는지 문서로 고정해 두는 편이 낫습니다. [REST 계약 설계 1편 · 미리보기](https://blog.stackademic.com/stop-designing-rest-apis-like-a-mid-level-dev-4advanced-patterns-senior-engineers-use-instead-c8ecbd116b27) · [REST 계약 설계 2편 · 미리보기](https://blog.stackademic.com/stop-designing-rest-apis-like-a-mid-level-dev-4advanced-patterns-senior-engineers-use-instead-1990a61f2df6) · [JSON 중첩과 값의 표현 · 미리보기](https://codingplainenglish.medium.com/stop-using-json-like-this-senior-dev-tips-inside-86f1c1702410)

몇백 MB인 강연 영상을 같은 API 서버가 끝까지 중계할 필요는 없습니다. 서버가 업로드할 객체와 허용할 작업을 결정하고 서명 URL을 발급하면, 클라이언트는 저장소로 직접 보낼 수 있습니다. API 서버가 요청을 승인한 시점과 파일 업로드가 끝난 시점은 별개이므로, 목록에 다운로드 가능으로 표시할 근거도 따로 정합니다. [서명 URL로 큰 파일 전송하기](https://medium.com/@priyasrivastava18official/system-design-pattern-handling-large-blobs-with-presigned-urls-the-secret-sauce-behind-0e73f4adbe63)

## 인터페이스를 처음 만든다면

처음 설계할 때는 접근할 **자원**, 가능한 **동작**, 생길 수 있는 **오류**, 재시도했을 때의 **결과**를 작은 표로 적어 봅니다. HTTP의 의미를 익히는 글, DB 테이블에서 곧바로 경로 이름을 정하는 관행을 짚는 글, 프로토콜과 인증·권한까지 다루는 발표는 이 표에서 서로 다른 칸을 점검하게 해 줍니다. [API 학습에서 먼저 볼 HTTP 기초 · 미리보기](https://medium.com/@kanishks772/i-asked-senior-engineers-how-they-mastered-apis-they-all-mentioned-these-topics-14175ac62fa0) · [테이블과 API 리소스 모델 · 미리보기](https://medium.com/@kanishks772/8-rest-api-design-rules-that-separate-senior-engineers-from-beginners-799245cdb674) · [REST·GraphQL과 인가 설계](https://levelup.gitconnected.com/how-to-design-apis-like-a-senior-engineer-rest-graphql-auth-security-e6dec6cf718f)

리소스와 하위 리소스에 관한 아래 글과 별도의 API 설계 글은 원문을 확인하지 못했습니다. 마지막 링크는 같은 주제를 다루는 저자의 공개 글 목록입니다. [리소스와 하위 리소스 설계 · 본문 미확인](https://medium.com/@habib11wahid/junior-devs-write-rest-apis-4-patterns-senior-devs-use-to-design-resources-and-sub-resources-bceb1058c602) · [API 설계 원문 · 본문 미확인](https://medium.com/skillstuff/how-to-design-apis-like-a-senior-engineer-d0fd4fc01419) · [HabibWahid의 글 목록 · 저자 목록](https://medium.com/@habib11wahid)
