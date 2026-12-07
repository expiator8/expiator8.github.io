---
slug: testing-open-source-tools
title: "오픈소스 도구를 바꾸기 전 돌려 볼 세 가지 실험"
date: 2026-12-04
description: "실제 입력의 호환성, 실행 환경의 권한, 유지 비용을 기준으로 개발 도구 후보를 좁힙니다."
categories: ["Software"]
tags: ["개발 노트"]
---

문서 검색 서비스에서 DOCX 변환기를 교체하려고 합니다. 후보 도구는 문서를 빨리 읽고 예시 파일도 문제없이 엽니다. 그런데 독자가 검색하는 것은 ‘2025년 겨울’이라는 문자열 하나가 아니라 **그 기간에 해당하는 두 열의 값과 측정 조건이 적힌 각주**입니다. 교체 판단에는 파일을 열었다는 성공 표시보다 이 관계가 출력에 보존됐다는 증거가 필요합니다.

## 실험 1. 잃어버리기 쉬운 관계를 파일 하나에 넣습니다

작은 표의 첫 행에서는 ‘겨울 관측’ 머리글을 두 열에 걸쳐 병합합니다. 둘째 행에는 ‘12월’과 ‘1월’, 셋째 행에는 12와 18을 씁니다. 18 뒤의 각주에는 ‘실내 측정값’이라고 적습니다. WordprocessingML에서는 셀이 차지하는 그리드 열 수와 각주 본문이 별도로 표현될 수 있습니다. 본문 텍스트만 차례로 읽으면 단어는 전부 남아도 관계는 사라질 수 있습니다. [Open XML 표의 열 병합](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.wordprocessing.tablecellproperties.gridspan?view=openxml-3.0.1) · [Open XML 각주](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.wordprocessing.footnote?view=openxml-3.0.1)

| 입력의 의미 | 검색용 출력의 통과 기준 | 놓치기 쉬운 실패 |
|---|---|---|
| ‘겨울 관측’ 아래에 두 달이 있음 | 12월과 1월 모두 같은 상위 머리글에 연결 | 1월이 옆 표의 열로 밀림 |
| 1월 값은 18 | 1월을 조회하면 18이 나옴 | 12와 18이 한 문자열로 합쳐짐 |
| 각주는 18에만 붙음 | 각주 표시에서 해당 본문으로 연결 | 각주 텍스트가 저장됐지만 어느 값의 설명인지 사라짐 |

비교용 정답은 독자가 사용할 관계만 담아도 됩니다. 예를 들어 기대 결과를 `겨울 관측 / 1월 / 18 / 실내 측정값` 한 줄로 기록합니다. 표를 Markdown으로 내보내는 도구와 JSON으로 내보내는 도구를 같은 문자열로 비교하면 표기법 차이까지 실패로 셉니다. 각각의 결과에서 이 네 값을 추출해 비교하면 바꿔도 되는 표현과 보존해야 할 의미가 갈립니다.

![겨울 관측 머리글이 12월과 1월을 묶고 1월 값 18에만 각주가 붙은 입력 예시](/img/development-notes/merged-cell-fixture.webp)

*변환기를 비교할 때 숫자 18과 각주가 모두 남았는지만 보면 둘 사이의 연결이 사라진 오류를 놓칩니다.*

## 실험 2. 어디까지 읽고 쓰는지 관찰합니다

변환기에 빈 작업 폴더, 읽기 전용 입력 폴더, 비어 있는 출력 폴더를 줍니다. 실제 업무가 오프라인 처리를 요구하면 외부 네트워크를 차단한 상태에서 같은 파일을 넣습니다. 성공 여부와 종료 코드, 출력 파일, 오류 로그를 기록합니다. 네트워크 없이 실패했을 때는 프로그램 시작 시 필요한 사전 다운로드와 문서 내용을 외부에 보내는 호출을 구분해야 배포 조건을 판단할 수 있습니다.

일부만 남은 손상 파일도 넣어 봅니다. 정상 종료를 반환했지만 빈 문서를 만들었다면 후속 검색 색인은 기존 정상 결과를 지워 버릴 수 있습니다. 실패 결과는 임시 위치에 두고, 필수 항목 검사를 통과한 출력만 기존 결과와 교체하는 편이 이 사례의 계약에 맞습니다.

Pranit Naik의 제과점 예시에서는 큰 주문의 답장과 연체 안내를 작성해도 주인이 승인하기 전에는 발송하지 않습니다. 문서 변환기에 공유 폴더나 알림 기능을 붙일 때도 이 차이를 시험할 수 있습니다. 변환에 성공한 파일이 로컬 출력 폴더에만 있는지, 별도의 게시 동작을 실행해야 다른 계정에서 보이는지 각각 확인합니다. 실패한 변환의 빈 파일로 공유 문서를 교체하는 사고도 이 경계에서 잡을 수 있습니다.

## 실험 3. 되돌릴 수 있는 범위에서 비교합니다

기존 도구가 계속 서비스하는 동안 작은 문서 묶음을 두 버전으로 변환합니다. 정상 처리 건수, 필수 관계 누락 건수, 문서당 시간, 가장 메모리를 많이 쓴 파일을 따로 기록합니다. 처리 시간이 크게 줄어도 각주가 있는 문서만 망가진다면, 각주 문서는 기존 경로에 남겨 두거나 지원이 갖춰질 때까지 교체를 미룰 수 있습니다.

Nitin Gavhane은 구독료 여러 개를 합산한 금액과 자신이 실제로 해지할 수 있는 금액을 나눕니다. 변환기를 자체 운영할 때도 기존 문서 구독을 편집용으로 계속 써야 한다면 그 구독료의 절감액은 0원입니다. 비교표에는 추가 서버비와 업그레이드 시간을 적고, 보관해 둔 설정과 원본으로 새 설치에서 같은 검색 결과를 복구할 수 있는지 한 번 확인합니다.

이때 남겨야 할 것은 ‘도구 A가 빠르다’는 판정 하나가 아닙니다. 비교한 버전, 입력 파일, 정답, 실행 옵션을 보관하면 다음 릴리스에서 **어느 실패가 사라지면 선택이 바뀌는지** 같은 실험으로 확인할 수 있습니다.

## 함께 읽은 글

- **입력 파일과 호환성**  [여러 문서 형식을 같은 모델로 읽기 · 공개 미리보기](https://githubdaily.medium.com/250x-faster-than-libreoffice-pure-rust-document-parsing-powerhouse-anydoc-boosts-document-parsing-c16ab607b743) · [문서 도구 교체와 기능 호환성 · 공개 미리보기](https://githubdaily.medium.com/cant-take-it-anymore-i-deleted-microsoft-office-on-my-mac-and-switched-to-this-319c4219ecfa) · [가벼운 헤드리스 브라우저 검토 · 공개 미리보기](https://medium.com/@monikasinghal713/rust-strikes-again-meet-obscura-the-headless-browser-making-chrome-look-like-a-memory-hog-e1236ad88cea) · [브라우저 안에서 운영체제 실행하기 · 공개 미리보기](https://python.plainenglish.io/10-github-repositories-that-are-pure-genius-d093b8c56b4a)
- **실행 환경**  [자가 호스팅 에이전트의 운영 책임 · 저자 공유 전문](https://medium.com/the-ai-studio/claude-just-launched-its-personal-ai-agent-claude-duet-993263d654db) · [읽기 전용으로 느린 기기 진단하기](https://medium.com/@JoshDubowsky/i-nearly-bought-a-new-laptop-claude-found-the-real-problem-in-ten-minutes-61061319a048) · [공유 링크와 공개 페이지의 차이 · 공개 미리보기](https://ai.plainenglish.io/your-claude-chats-are-on-google-anthropic-says-thats-your-fault-e2df6558f3fb) · [macOS에서 Linux 환경 실행하기 · 공개 미리보기](https://medium.com/@cdcore/the-day-apple-turned-your-macbook-into-a-linux-box-b3005a5f8c21) · [로컬 파일을 직접 다루는 자동화 · 공개 미리보기](https://medium.com/@JustSnehal/claude-code-just-replaced-10-apps-for-me-25-non-coding-use-cases-cfd152653182) · [언어와 런타임의 보안 책임 · 공개 미리보기](https://medium.com/@jankammerath/think-php2shell-was-bad-php-is-about-to-face-an-absolute-bloodbath-f00dbd6c8eb1)
- **도입과 유지 비용**  [자가 호스팅 후보의 유지 비용 · 저자 공유 전문](https://nitingavhane.medium.com/18-github-repos-that-can-replace-744-a-year-of-subscriptions-7f44d6ad67e3) · [인기 저장소에서 업무용 후보 고르기](https://21zerixpm.medium.com/10-github-trending-repos-today-that-actually-make-you-a-better-developer-f9a8e5b91ffb) · [구독형 도구의 오픈소스 대안 · 공개 미리보기](https://levelup.gitconnected.com/open-source-apps-to-replace-your-every-subscription-and-dont-suck-fe355bae7c75)
