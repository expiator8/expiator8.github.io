---
slug: engineering-workflows-field-notes
title: "코드가 동작한 다음에 남는 문제들"
date: 2026-07-02
description: "실패를 어디에서 관찰하고 누가 고칠 수 있는지에 따라 코드의 경계와 검토 순서를 정합니다."
categories: [Software]
tags: [개발 노트]
---


동네 체육관의 예약 화면에서 빈 시간이 사라지지 않는다고 가정해 봅시다. 화면을 새로 그릴지, 조회 응답을 줄일지, 예약 상태를 갱신할지는 원인을 찾은 뒤에 정할 일입니다. 비슷해 보이는 버그도 고칠 위치가 다릅니다.

## 화면에서 보인 증상을 입력까지 추적하기

느린 대시보드의 원인이 브라우저에 과도한 데이터를 보내는 API일 수 있다는 사례입니다. 응답 크기와 화면 처리 시간을 따로 재면 어느 쪽을 바꿔야 할지 판단할 수 있습니다. [보이는 문제와 원인 · 공개 부분](https://medium.com/skillstuff/most-developers-are-solving-the-wrong-problem-a436641f9148)

화면에서 버튼을 숨기는 것과 서버가 요청자의 접근을 검증하는 것은 별개의 일입니다. 예약 변경처럼 보호해야 하는 동작의 권한은 실제 처리 지점에서 확인합니다. [인증 검사의 위치 · 공개 부분](https://medium.com/skillstuff/the-authentication-mistake-that-created-a-security-hole-9ec525d88545)

각 메서드가 예외를 잡고 정상처럼 반환하면 어느 호출자가 실패를 수습할지 알 수 없습니다. 실패를 처리할 수 있는 계층과 진단 정보를 남길 지점을 정합니다. [자바 예외 처리 · 공개 부분](https://blog.stackademic.com/junior-devs-use-try-catch-everywhere-senior-devs-use-these-4-exception-handling-patterns-dcd869ed6551)

## 다음 사람이 변경할 수 있는 코드

운영 중 고장난 코드를 고친 경험이 코드의 평가 기준을 바꿨다는 글입니다. 다음 수정자가 전제 조건을 읽고 실패 범위를 예상할 수 있는지 살펴봅니다. [유지보수에서 드러나는 코드 패턴 · 공개 부분](https://medium.com/skillstuff/7-coding-patterns-i-stole-from-senior-engineers-c95f757e52a6)

저자가 동료에게 배운 습관에는 코드를 쓰기 전에 질문하고 기존 기능을 먼저 덜어 내는 일이 있습니다. 이름만으로 무엇을 읽거나 바꾸는지 알 수 있는지도 검토합니다. [구현 전에 남겨 두는 질문 · 공개 부분](https://medium.com/skillstuff/9-coding-habits-i-learned-from-senior-engineers-eaff0937e100)

동작을 설명하는 코드가 과도한 추상화보다 수정하기 쉬웠던 경험을 다룹니다. 이름과 흐름을 따라 실제 업무 규칙까지 바로 읽을 수 있는지 확인합니다. [단순한 코드의 유지보수 · 공개 부분](https://medium.com/skillstuff/simple-code-is-what-senior-engineers-fight-for-562867675c48)

한 업무 규칙이 웹 요청, 배치, 모바일 등 여러 곳에서 조금씩 달라지는 문제입니다. 같은 정책이어야 하는 판단부터 모아 어느 곳이 기준인지 정합니다. [반복해서 생기는 코드 구조 · 공개 부분](https://medium.com/skillstuff/the-dirty-code-pattern-developers-keep-rebuilding-462fd69024af)

안전 요구가 높은 소프트웨어의 규칙을 도구로 검사할 수 있을 만큼 작게 만드는 접근을 소개합니다. 팀 규칙도 실제로 판정할 입력과 허용 범위가 있어야 검토에 쓸 수 있습니다. [오류에 강한 코딩 규칙과 AI · 공개 부분](https://medium.com/@lordmoma/the-rules-nasa-uses-to-write-code-that-cant-fail-your-ai-tools-break-all-of-them-8d0377998efb)
