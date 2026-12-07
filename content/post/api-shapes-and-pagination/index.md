---
slug: api-shapes-and-pagination
title: "목록 API를 처음 쓰는 사람에게 무엇을 약속할까?"
date: 2026-09-07
description: "리소스 이름, 페이지 경계, 오류 응답, 큰 파일 업로드를 호출자의 입장에서 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

강연 자료실 목록에서 첫 페이지를 본 뒤 다음 페이지를 눌렀더니, 방금 본 강연 자료가 다시 나왔습니다. 응답은 매번 두 건씩 정상으로 왔고 서버 오류도 없었습니다. 원인은 두 요청 사이에 새 자료가 하나 추가된 데 있었습니다. 이 예시로 페이지 경계를 어떻게 정할지, 그리고 목록 API를 처음 쓰는 사람에게 무엇을 약속할지 살펴봅니다.

## 손으로 계산하는 두 번째 페이지

두 번째 페이지를 오프셋 방식과 커서 방식으로 직접 계산해 보면 차이가 드러납니다. 오프셋(offset) 방식은 ‘앞의 몇 건을 건너뛰고 다음 몇 건’을 요청합니다. 커서(cursor) 방식은 ‘마지막으로 본 항목 다음부터’를 요청합니다.

자료는 게시 시각이 최신인 순서로 정렬하고, 시각이 같으면 ID가 큰 자료를 먼저 보냅니다. 예시 데이터는 (게시 시각, ID) 쌍으로 `(10:02, 9), (10:01, 8), (10:01, 7), (10:00, 6)`입니다. 페이지 크기는 2입니다.

1. 첫 요청은 9번과 8번을 받습니다.
2. 그 사이 10:03에 10번 자료가 올라옵니다. 이제 순서는 10, 9, 8, 7, 6입니다.
3. 앞의 두 행을 건너뛰는 오프셋 방식으로 두 번째 페이지를 요청하면 8번과 7번을 받습니다. 앞 페이지에서 본 8번이 다시 나옵니다.
4. 커서 방식으로 ‘마지막으로 본 10:01의 8번 다음부터’ 요청하면 7번과 6번을 받습니다. 8번과 같은 시각인 7번도 빠지지 않습니다.

![9와 8을 읽은 후 10이 추가되면 OFFSET은 8과 7, 커서는 7과 6을 반환합니다.](/img/development-notes/cursor-after-insert.webp)

*각 칸은 자료의 ID입니다. 새 행 하나가 들어오면 목록에서의 위치는 밀려도, 이미 읽은 행의 정렬값은 그대로입니다.*

## 커서 안에는 무엇이 필요한가

커서에는 마지막으로 보낸 항목의 정렬값, 즉 게시 시각과 ID가 모두 들어 있어야 합니다. 첫 응답에는 항목과 함께 서버가 만든 불투명한(opaque) 다음 커서를 넣습니다. 불투명하다는 것은 클라이언트가 그 내용을 해석하거나 고치지 않는다는 뜻입니다. 클라이언트는 받은 커서를 첫 요청과 같은 필터와 함께 그대로 다시 보냅니다. 서버는 커서에서 마지막 게시 시각과 ID를 꺼내 다음 순서로 조회합니다. 이 예시는 게시 시각과 ID가 모두 NULL이 아니고, 게시한 뒤에는 바뀌지 않는다고 가정합니다.

```sql
SELECT id, published_at, title
FROM talk_material
WHERE (published_at, id) < (:last_time, :last_id)
ORDER BY published_at DESC, id DESC
LIMIT 3;
```

`:last_time`과 `:last_id`는 커서에서 꺼낸 값을 넣는 바인딩 인자입니다. 페이지 크기가 2이므로 세 건을 읽되 두 건만 반환합니다. 세 번째 행이 있으면 **반환한 두 번째 행**을 다음 커서의 기준으로 삼습니다. 세 번째 행을 커서로 삼으면 다음 페이지가 그 다음부터 시작해 그 자료 한 건을 건너뜁니다.

조건을 잘못 쓰면 생기는 문제도 있습니다. 시각만 비교하면 8번과 같은 시각인 7번이 빠집니다. 정렬 방향과 커서 조건의 방향이 다르면 이미 본 더 최근의 행이 다시 들어옵니다. 인덱스도 실제 필터와 정렬 순서에 맞는지 실행 계획으로 확인합니다. [PostgreSQL의 행 비교](https://www.postgresql.org/docs/current/functions-comparisons.html) · [LIMIT과 정렬](https://www.postgresql.org/docs/current/queries-limit.html)

## 처음 붙이는 클라이언트가 알아야 할 계약

처음 연동하는 사람은 경로만 보고 진입점을 짐작할 수 있어야 하고, 페이지가 어떻게 동작하는지는 문서로 알 수 있어야 합니다. 자원 이름과 HTTP 메서드로 진입점을 예상할 수 있게 합니다. 예시에서는 목록을 `GET /talk-materials`로, 한 건을 `GET /talk-materials/8`로 찾습니다.

경로가 안정돼 있어도 페이지의 의미는 문서로 약속해야 합니다. 예를 들어 두 번째 페이지를 요청하는 중에 검색어나 정렬이 바뀌었다면 첫 페이지부터 다시 시작한다고 적어 둡니다. 다른 조건으로 만든 커서나 손상된 커서를 보냈을 때 어떤 오류가 오는지도 명시합니다. 그래야 클라이언트가 ‘마지막 페이지라서 끝난 것’과 ‘입력이 잘못된 것’을 구분할 수 있습니다.

커서를 쓴다고 해서 전체 목록이 첫 요청 시점의 모습으로 고정되지는 않습니다. 페이지를 넘기는 중에 자료가 삭제되면 그 자료는 빠질 수 있습니다. 정렬 키를 수정할 수 있는 데이터라면 항목이 페이지 경계를 다시 넘을 수 있습니다. 그래서 특정 시점의 전체 결과가 필요한 다운로드와 ‘더 보기’ 목록은 서로 다른 계약으로 다룹니다.

자료에 달린 큰 첨부 파일은 목록 응답에 바이트를 넣지 않고, 접근이 허용된 사용자가 그 파일을 선택했을 때만 다운로드 주소를 받게 설계할 수 있습니다. 업로드를 승인한 것과 실제로 저장이 끝난 것도 구별해야, 아직 저장되지 않은 파일을 목록에서 ‘다운로드 가능’으로 표시하지 않습니다.

정리하면, 목록 API를 처음 쓰는 사람에게 약속할 것은 경로 이름만이 아닙니다. 페이지가 어떻게 이어지고 언제 끝나는지, 잘못된 요청에는 무엇이 오는지도 약속해야 합니다. 그래서 API 예시에는 첫 페이지, 마지막 페이지, 잘못된 커서, 처리 중인 첨부가 각각 어떻게 보이는지까지 남겨 둡니다.

## 함께 읽은 글

- **페이지 경계**  [NestJS의 안정된 정렬과 커서](https://medium.com/@Modexa/pagination-in-nestjs-fast-pages-happy-users-812d8d457c7f) · [페이지 번호와 커서의 차이 · 미리보기](https://blog.stackademic.com/like-a-senior-api-pagination-101-5d0382c7d79c)
- **표현·오류·재전송**  [JSON 중첩과 값의 표현 · 미리보기](https://codingplainenglish.medium.com/stop-using-json-like-this-senior-dev-tips-inside-86f1c1702410) · [REST 계약 설계 1편 · 미리보기](https://blog.stackademic.com/stop-designing-rest-apis-like-a-mid-level-dev-4advanced-patterns-senior-engineers-use-instead-c8ecbd116b27) · [REST 계약 설계 2편 · 미리보기](https://blog.stackademic.com/stop-designing-rest-apis-like-a-mid-level-dev-4advanced-patterns-senior-engineers-use-instead-1990a61f2df6) · [서명 URL로 큰 파일 전송하기](https://medium.com/@priyasrivastava18official/system-design-pattern-handling-large-blobs-with-presigned-urls-the-secret-sauce-behind-0e73f4adbe63)
- **통합 경험과 자원 설계**  [클라이언트가 쉽게 통합할 수 있는 API](https://javascript.plainenglish.io/design-your-api-like-a-senior-engineer-9db7da681a92) · [API 학습에서 먼저 볼 HTTP 기초 · 미리보기](https://medium.com/@kanishks772/i-asked-senior-engineers-how-they-mastered-apis-they-all-mentioned-these-topics-14175ac62fa0) · [테이블과 API 리소스 모델 · 미리보기](https://medium.com/@kanishks772/8-rest-api-design-rules-that-separate-senior-engineers-from-beginners-799245cdb674) · [REST·GraphQL과 인가 설계](https://levelup.gitconnected.com/how-to-design-apis-like-a-senior-engineer-rest-graphql-auth-security-e6dec6cf718f)
- **설계 글 및 저자 목록**  [리소스와 하위 리소스 설계 · 본문 미확인](https://medium.com/@habib11wahid/junior-devs-write-rest-apis-4-patterns-senior-devs-use-to-design-resources-and-sub-resources-bceb1058c602) · [예측할 수 있는 자원 경로와 HTTP 동작 · 공개 미리보기](https://medium.com/skillstuff/how-to-design-apis-like-a-senior-engineer-d0fd4fc01419) · [HabibWahid의 글 목록 · 저자 목록](https://medium.com/@habib11wahid)
