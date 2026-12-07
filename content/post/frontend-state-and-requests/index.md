---
slug: frontend-state-and-requests
title: "화면의 상태를 누가 소유할까?"
date: 2026-02-05
description: "색상 모드, 입력 중인 값, 서버 데이터, 실시간 갱신을 예로 들어 프런트엔드에서 상태가 바뀌는 지점을 찾습니다."
categories: [Software]
tags: [개발 노트]
---

일정 검색창에 ‘봄’을 입력한 뒤 ‘봄밤’으로 고쳤습니다. 입력창에는 ‘봄밤’이 남았는데 목록은 ‘봄 소풍’으로 바뀝니다. 화면을 소유한 컴포넌트는 하나지만 두 요청이 서로 다른 시점의 상태를 갖고 있기 때문입니다.

## 어떤 응답이 화면을 바꿨나

네트워크 지연을 조절할 수 있는 가짜 검색 함수에 다음 순서로 응답을 돌려주게 합니다. 시간은 설명용입니다.

| 순서 | 사용자 또는 네트워크가 한 일 | 목록에 표시해도 되는 결과 |
| --- | --- | --- |
| 1 | ‘봄’ 검색 A 시작 | 아직 없음 |
| 2 | ‘봄밤’ 검색 B 시작 | 아직 없음 |
| 3 | B가 ‘봄밤 관측회’를 반환 | 봄밤 관측회 |
| 4 | A가 뒤늦게 ‘봄 소풍’을 반환 | 봄밤 관측회 유지 |

마지막 단계에서 버그를 재현하려면 B가 먼저 끝나게 해야 합니다. 요청을 항상 생성 순서대로 끝내는 테스트는 이 오류를 놓칩니다. 키 입력을 묶는 디바운스는 서버로 나가는 요청 수를 줄일 수 있지만 이미 나간 두 요청의 완료 순서를 정하지는 않습니다.

![봄밤 요청이 먼저 응답하고 봄 요청이 마지막에 응답했지만 검색창과 결과가 봄밤으로 유지된 화면](/img/development-notes/search-stale-response.png)

*예제 검색 화면을 로컬 서버에 연결해 직접 재현했습니다. 표의 세 번째 줄에서 ‘봄밤 관측회’를 표시한 뒤, 네 번째 줄에서 이전 요청의 응답을 받습니다. 마지막으로 받은 응답과 화면에 남길 응답이 달라지는 순간입니다. [React 문서의 비동기 요청 순서 예시](https://react.dev/reference/react/useEffect#fetching-data-with-effects)*

## 서버가 가진 결과와 지금 화면에 필요한 결과

검색어는 타이핑하는 사람이 즉시 바꾸는 값입니다. 응답은 특정 검색어의 특정 실행에서 관찰한 값입니다. 다음 코드는 실행 번호를 클로저에 남겨 **현재 실행만** 결과나 오류를 표시하게 합니다. `findEvents`와 두 표시 함수는 각각 검색 API와 화면 갱신 함수라고 가정합니다.

```js
let latestRequest = 0;

async function searchEvents(query) {
  const request = ++latestRequest;
  try {
    const events = await findEvents(query);
    if (request === latestRequest) showEvents(events);
  } catch (error) {
    if (request === latestRequest) showSearchError(error);
  }
}
```

A가 성공하는 경우뿐 아니라 늦게 실패하는 경우에도 B의 정상 결과가 오류 화면으로 덮이지 않아야 합니다. 검색 화면을 떠날 때는 현재 실행을 무효화하고, `fetch`를 사용한다면 `AbortController`로 불필요한 응답 수신을 중단할 수도 있습니다. 취소가 서버에서 이미 시작된 처리를 되돌린다는 보장은 없습니다. [MDN의 요청 취소](https://developer.mozilla.org/en-US/docs/Web/API/AbortController/abort)

### 최신 요청의 응답도 읽을 수 없는 경우

일정 목록은 뜨는데 응답 헤더로 보낸 ‘남은 검색 횟수’만 비어 있다고 해봅시다. 화면과 API의 출처가 다릅니다. Edgars Garsneks가 구분한 두 헤더를 이용하면 어디를 확인할지 좁힐 수 있습니다.

| 브라우저에서 확인한 결과 | 검색 API에서 살펴볼 설정 |
| --- | --- |
| 추적용 `X-Request-Id`를 붙인 뒤 `OPTIONS`만 보이고 실제 `GET`은 없음 | 사전 요청의 응답에서 화면의 출처를 허용하고 `Access-Control-Allow-Headers`에 `X-Request-Id`를 포함하는지 확인합니다. |
| `GET` 본문을 화면에 표시했고 네트워크 패널에는 `X-RateLimit-Remaining`도 있음. JavaScript로 이 헤더를 읽으면 `null` | 실제 응답의 `Access-Control-Expose-Headers`에 읽을 헤더 이름이 있는지 확인합니다. |

첫 경우에는 실제 검색 요청이 API까지 도달하지 않았고, 둘째 경우에는 최신 결과가 이미 도착했습니다. 둘 다 실행 번호를 바꿔도 고쳐지지 않습니다. 이 규칙은 브라우저가 응답을 공유하는 범위를 정합니다. 검색 권한은 API에서 요청마다 확인합니다. [MDN의 CORS 동작](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)

## 값마다 권위 있는 출처가 다르다

시스템의 밝은·어두운 모드는 색상 체계에 따라 브라우저가 표현할 수 있습니다. 창마다 선택값을 복제하면 운영체제 설정 변경을 모두 따라가야 합니다. 반대로 여러 사람이 편집하는 일정 제목은 최초 조회 뒤 WebSocket 알림으로도 바뀔 수 있습니다. 그때는 이 예시의 ‘마지막으로 시작한 내 요청’만으로 최신 제목을 정하지 못합니다. 응답과 알림이 공유하는 서버 버전이 필요한지 질문해야 합니다. 상태를 어디에 둘지 정할 때에는 누가 값을 결정하는지와 **어떤 변경이 이전 변경보다 나중인지 어떻게 알 수 있는지**를 함께 적어 봅니다.

## 함께 읽은 글

- **브라우저 상태와 타입**  [CSS 색상 모드를 TypeScript 토큰으로 옮기기](https://www.designsystemscollective.com/how-i-built-csss-light-dark-in-typescript-a0acea6aac66) · [같은 문자열인 ID를 구분하는 타입 · 공개 미리보기](https://nagibaba.medium.com/typescript-patterns-that-made-my-code-self-documenting-3c0fe8bcd002) · [기본 JavaScript로 표현하는 패턴 · 미리보기](https://javascript.plainenglish.io/5-vanilla-js-patterns-that-replace-entire-libraries-3d22445bfbc0)
- **화면 구조와 프레임워크**  [상태를 어디에 둘지 결정하기 · 미리보기](https://medium.com/@hritvikom/senior-frontend-developer-best-practices-df7f4a5fcb94) · [React 컴포넌트와 기능 경계 · 미리보기](https://medium.com/@hritvikom/how-senior-frontend-developers-think-about-react-architecture-d6ef1db7f852) · [Marko와 React를 비교한 계기 · 미리보기](https://medium.com/@arnoldgunter/why-im-ditching-react-ff9eb90734eb)
- **요청과 실시간 갱신**  [프런트엔드 요청 부하 · 미리보기](https://javascript.plainenglish.io/how-frontend-developers-can-handle-millions-of-api-requests-without-crashing-everything-dc464a82c46d) · [브라우저의 CORS 오류 · 저자 공유 전문](https://levelup.gitconnected.com/cors-explained-stop-struggling-with-cross-origin-errors-48ebeafcb5df) · [React와 NestJS의 실시간 변경 알림](https://medium.com/sisalhubs/real-time-communication-with-websockets-in-react-js-and-nestjs-842337fbade3)
- **삭제 표시가 남은 주소**  [TypeScript 실수에 관한 원래 주소 · 삭제 표시](https://medium.com/@Krishnajlathi/10-typescript-mistakes-that-make-you-look-like-a-beginner-9cdc49d396f1)
