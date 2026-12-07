---
slug: frontend-state-and-requests
title: "화면의 상태를 누가 소유할까?"
date: 2026-02-05
description: "색상 모드, 입력 중인 값, 서버 데이터, 실시간 갱신을 예로 들어 프런트엔드에서 상태가 바뀌는 지점을 찾습니다."
categories: [Software]
tags: [개발 노트]
---

일정표를 만드는 화면에는 성격이 다른 값들이 모입니다. 방금 입력한 제목은 아직 내 브라우저에만 있고, 저장된 제목은 다른 사용자에게도 보여야 합니다. 이 둘을 같은 값으로 취급하면 저장 실패 한 번에 입력값까지 사라집니다.

## 브라우저가 이미 아는 상태

밝은 모드와 어두운 모드에 다른 색을 적용하는 일은 CSS의 색상 체계로 표현할 수 있습니다. TypeScript에서 유사한 토큰을 만드는 글은 같은 토큰을 여러 환경에서 쓸 때 시스템 설정 변경을 언제 감지하고 구독을 어떻게 끝낼지까지 문제가 넓어진다는 점을 보여 줍니다. 라이브러리를 추가할 때에도 현재 플랫폼이 제공하는 동작과 직접 유지할 부분을 따져볼 만합니다. [CSS 색상 모드를 TypeScript 토큰으로 옮기기](https://www.designsystemscollective.com/how-i-built-csss-light-dark-in-typescript-a0acea6aac66) · [기본 JavaScript로 표현하는 패턴 · 미리보기](https://javascript.plainenglish.io/5-vanilla-js-patterns-that-replace-entire-libraries-3d22445bfbc0)

지역 상태를 컴포넌트 내부에 두면 사용처 가까이에서 바꿀 수 있습니다. 반면 공유 편집 데이터는 어느 화면이 원본을 들고 있는지 정해야 합니다. 프런트엔드 설계 글은 상태를 배치하는 기준, React 아키텍처 글은 화면 모양대로 나눈 컴포넌트가 커질 때 생기는 문제를 소개합니다. 프레임워크를 비교할 때도 자신이 구현할 화면과 상호작용이 측정 사례와 비슷한지 먼저 봅니다. [상태를 어디에 둘지 결정하기 · 미리보기](https://medium.com/@hritvikom/senior-frontend-developer-best-practices-df7f4a5fcb94) · [React 컴포넌트와 기능 경계 · 미리보기](https://medium.com/@hritvikom/how-senior-frontend-developers-think-about-react-architecture-d6ef1db7f852) · [Marko와 React를 비교한 계기 · 미리보기](https://medium.com/@arnoldgunter/why-im-ditching-react-ff9eb90734eb)

## 요청을 시작하거나 중단하는 주체

검색어를 입력할 때 매 키 입력이 서버 요청이 되면 먼저 보낸 느린 응답이 최신 화면을 덮을 수 있습니다. 요청 시간을 줄이는 문제와 응답 순서를 지키는 문제는 따로 재현해야 합니다. 다른 출처로 보낸 요청은 브라우저의 CORS 검사도 거칩니다. 네트워크 패널에서 사전 요청과 실제 요청 중 어디까지 나갔는지를 보면 애플리케이션 처리 오류와 구분할 수 있습니다. [프런트엔드 요청 부하 · 미리보기](https://javascript.plainenglish.io/how-frontend-developers-can-handle-millions-of-api-requests-without-crashing-everything-dc464a82c46d) · [브라우저의 CORS 오류 · 미리보기](https://levelup.gitconnected.com/cors-explained-stop-struggling-with-cross-origin-errors-48ebeafcb5df)

서버가 WebSocket으로 다른 사용자의 변경을 알려 준다면 화면은 최초 조회와 이후 알림을 모두 받습니다. 실시간 공동 편집 사례처럼 두 경로가 같은 항목을 가리킬 때에는 어느 시점의 값을 반영할지 정해야 합니다. TypeScript 예시에서는 둘 다 문자열이던 서로 다른 종류의 ID를 브랜드 타입으로 구분합니다. 타입은 내부 혼동을 찾는 데 도움이 되고, 수신한 메시지 값의 검증은 별도로 필요합니다. [React와 NestJS의 실시간 변경 알림](https://medium.com/sisalhubs/real-time-communication-with-websockets-in-react-js-and-nestjs-842337fbade3) · [같은 문자열인 ID를 구분하는 타입 · 미리보기](https://nagibaba.medium.com/typescript-patterns-that-made-my-code-self-documenting-3c0fe8bcd002)

저장 당시 삭제 표시가 남은 글은 내용 확인이 어려워 참고 주소만 남깁니다. [TypeScript 실수에 관한 원래 주소 · 삭제 표시](https://medium.com/@Krishnajlathi/10-typescript-mistakes-that-make-you-look-like-a-beginner-9cdc49d396f1)
