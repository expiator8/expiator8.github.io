---
slug: engineering-workflows-field-notes
title: "코드가 동작한 다음에 남는 문제들"
date: 2026-07-02
description: "실패를 어디에서 관찰하고 누가 고칠 수 있는지에 따라 코드의 경계와 검토 순서를 정합니다."
categories: [Software]
tags: [개발 노트]
---

체육관 예약 화면에서 오후 7시 코트가 사라졌습니다. 손님이 “벌써 다 찼나요?”라고 묻습니다. 예약 화면에는 ‘예약 가능한 시간이 없습니다’라고 적혀 있습니다. 그런데 이 문구는 자리가 모두 팔렸을 때도, 서버가 시간표를 읽지 못했을 때도 나타날 수 있습니다. 어느 쪽이냐에 따라 손님에게 할 대답부터 달라집니다.

## 빈 배열 한 개가 두 가지 사실을 말할 때

예시 시스템의 목록 API는 시간표를 읽어 빈 시간만 돌려줍니다. 어느 날 저장소 연결에 실패하자 예외 처리 코드가 빈 배열을 반환했다고 합시다. 브라우저가 받은 것은 정상 응답인 `200 []`입니다. 화면 개발자가 이 응답만 보고 아무리 다시 그려도 빈자리는 나타나지 않습니다.

원인을 좁히려면 이번 요청을 서버 쪽 기록과 짝지어 봅니다. 조회가 성공해 0건이었는지, 조회 자체가 끝나지 않았는지 알아야 합니다. 이 구분이 사라진 지점은 화면보다 한 단계 앞, 저장소의 예외를 정상 응답으로 바꾼 곳입니다.

|같은 화면에서 시험할 입력|서버의 예상 응답|손님에게 보여 줄 결과|
|---|---|---|
|모든 코트가 예약된 날짜|200, 빈 목록|해당 날짜에는 자리가 없음|
|7시 코트 하나가 비어 있는 날짜|200, 빈자리 한 건|7시 선택 가능|
|시간표 저장소가 일시적으로 응답하지 않음|503|시간표를 불러오지 못함, 다시 시도 가능|

이 표에서는 일시적인 의존성 장애 때문에 요청을 수행할 수 없을 때 503을 사용하기로 정했습니다. 재시도가 가능한 때를 알고 있는 경우에만 서버가 `Retry-After`도 줄 수 있습니다. 날짜 자체가 잘못된 요청이나 사용자의 접근 권한까지 같은 방식으로 처리하면 또 다른 원인이 한데 섞입니다. [503 응답의 의미](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/503)

## 고친 위치를 확인하는 세 번의 관찰

첫 번째는 저장소가 성공적으로 빈 목록을 돌려주는 경우입니다. 원래의 매진 안내가 유지돼야 합니다. 두 번째는 조회 중 연결이 끊기는 경우입니다. 서버는 실패를 기록하고 화면은 다시 시도할 방법을 보여 줘야 합니다. 세 번째는 연결을 복구한 뒤 같은 날짜를 다시 여는 경우입니다. 남은 자리가 나타나야 하며, 앞서 표시한 오류 문구도 사라져야 합니다.

요청 식별자와 조회 결과의 종류만 연결해 두면 운영 기록에서도 세 경우를 구별할 수 있습니다. 정상 응답의 빈 목록 비율만 수집하면 장애 동안 오히려 ‘매진일이 많았던 날’로 보일 수 있습니다. 반대로 데이터가 0건일 때마다 경보를 울리면 진짜 매진 날이 매번 장애로 기록됩니다.

## 리뷰에서 잡을 한 줄

`catch`를 발견하면 먼저 **이 호출자는 실패 뒤에 올바른 결과를 스스로 만들 수 있는가?**라고 묻습니다. 빈 시간의 진실을 아는 곳이 저장소뿐이라면 그곳을 읽지 못한 호출자는 ‘자리 없음’을 단정할 근거가 없습니다. 실패를 화면의 사용 가능한 행동으로 바꾸는 일과 실패를 정상 데이터로 바꾸는 일은 이 지점에서 갈립니다.

## 더 읽기

오류가 보인 곳에서 원인까지 거슬러 가려면 [보이는 문제와 원인 · 공개 부분](https://medium.com/skillstuff/most-developers-are-solving-the-wrong-problem-a436641f9148)과 [자바 예외 처리 · 공개 부분](https://blog.stackademic.com/junior-devs-use-try-catch-everywhere-senior-devs-use-these-4-exception-handling-patterns-dcd869ed6551)을 이어 읽을 수 있습니다. 정책이 여러 호출부에서 달라지는 경우는 [반복해서 생기는 코드 구조 · 공개 부분](https://medium.com/skillstuff/the-dirty-code-pattern-developers-keep-rebuilding-462fd69024af), 서버와 화면 사이의 권한 경계는 [인증 검사의 위치 · 공개 부분](https://medium.com/skillstuff/the-authentication-mistake-that-created-a-security-hole-9ec525d88545)에서 다룹니다.

[유지보수에서 드러나는 코드 패턴 · 공개 부분](https://medium.com/skillstuff/7-coding-patterns-i-stole-from-senior-engineers-c95f757e52a6), [구현 전에 남겨 두는 질문 · 공개 부분](https://medium.com/skillstuff/9-coding-habits-i-learned-from-senior-engineers-eaff0937e100), [단순한 코드의 유지보수 · 공개 부분](https://medium.com/skillstuff/simple-code-is-what-senior-engineers-fight-for-562867675c48)은 다음 수정자가 변경 의도를 읽을 수 있는지를 묻습니다. 검토할 규칙을 작게 정하는 관점은 [오류에 강한 코딩 규칙과 AI · 공개 부분](https://medium.com/@lordmoma/the-rules-nasa-uses-to-write-code-that-cant-fail-your-ai-tools-break-all-of-them-8d0377998efb)에 이어집니다.
