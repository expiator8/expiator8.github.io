---
slug: product-interface-design-decisions
title: "화면 자동화와 제품 설계에서 남는 결정"
date: 2026-07-09
description: "반복되는 UI를 만드는 비용과 사용자가 목적을 달성하는 비용을 나누어 봅니다."
categories: [Software]
tags: [개발 노트]
---

캠핑 장비를 반납할 날이 월요일입니다. 이용자가 ‘금요일까지 연장’을 누르자 초록색 체크와 함께 “완료했습니다”가 떴습니다. 이용자는 금요일에 오면 된다고 이해합니다. 관리자가 다음 예약을 확인한 뒤 승인해야 하는 서비스라면, 이 순간 확정한 것은 **연장 신청의 접수**뿐입니다. 화면을 빨리 만들 수 있어도 어떤 약속을 사용자에게 했는지는 제품을 만드는 쪽이 정해야 합니다.

## 눌렀을 때 바뀌는 값 두 개

화면에서 따로 표시할 값은 ‘현재 반납일’과 ‘연장 신청 상태’입니다. 예시에서 연장은 한 번에 한 건만 신청할 수 있고 관리자가 승인해야 효력이 생깁니다. 상태를 두 칸으로 펼치면 버튼 문구부터 달라집니다.

|사용자가 마주한 순간|현재 반납일|화면에 나타날 안내|
|---|---|---|
|신청 전|월요일|금요일까지 연장 신청|
|서버가 신청을 접수함|월요일|신청 접수 · 금요일까지 연장 심사 중|
|담당자가 승인함|금요일|연장 승인 · 금요일까지 반납|
|담당자가 거절함|월요일|연장 불가 · 월요일까지 반납|

‘접수됨’에서 버튼을 잠그는 것은 중복 클릭을 줄이는 데 도움이 됩니다. 그렇지만 새로고침하면 로컬 버튼 상태가 사라집니다. 이때 서버가 현재 반납일과 진행 중인 신청을 함께 돌려줘야 같은 안내를 다시 만들 수 있습니다. 응답이 늦어지면 ‘전송 중’이라고 알려 주고, 접수 확인이 오기 전에 화면에서 반납일 자체를 옮기지 않습니다.

![장비 대여 연장 요청을 접수한 뒤 승인과 거절로 나뉘는 상태 변화](/img/development-notes/extension-state.webp)

*요청 접수 뒤에 바뀐 값은 심사 상태입니다. 새 반납일은 승인이 확정됐을 때 표시합니다.*

## 다듬을 문구보다 먼저 시험할 행동

이용자에게 접수 화면만 보여 주고 “언제까지 반납해야 하나요?”라고 물어봅니다. 금요일이라고 답한다면 초록색을 다른 색으로 바꾸는 것만으로 해결하기 어렵습니다. 현재 의무와 희망 날짜가 어느 위치에 어떤 문구로 표시되는지 다시 봅니다. 승인된 화면에서 같은 질문을 했을 때는 금요일이라는 답이 나와야 합니다.

화면을 계속 보고 있지 않은 사용자도 접수를 알아야 합니다. 기존 화면의 한 부분만 바뀌면 키보드 초점을 불필요하게 옮기지 않고, 보조기술이 상태 메시지를 알아차릴 수 있는 영역에 결과를 표시할 수 있습니다. 읽어 줄 문장에는 ‘완료’ 대신 무엇이 접수됐는지를 담습니다. 새로고침 뒤에는 사라지는 알림만 두지 말고 신청 기록에도 현재 상태를 남깁니다. [W3C에서 설명하는 상태 메시지](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)

심사 중 안내를 강조하더라도 현재 반납일을 보던 자리는 유지합니다. 사용자가 월요일이라는 날짜를 확인하려고 화면을 다시 익힐 이유가 없습니다. 이 화면에서 이용자가 할 일은 신청 상태를 확인하는 것이고, 운영자가 할 일은 어제와 오늘의 상태 문구를 대조하는 것입니다. 상태별 날짜와 안내를 한 표에서 관리한 뒤 같은 자료로 이용자용 HTML을 그리면, 운영자는 변경한 셀을 검토하고 이용자는 자신에게 해당하는 한 줄을 읽을 수 있습니다.

![텐트 반납일은 월요일이고 금요일까지 연장 신청은 심사 중으로 남은 대여 내역](/img/development-notes/loan-pending-after-reload.png)

*연장을 신청하고 페이지를 새로 고쳐 직접 재현한 대여 내역입니다. 서버에서 접수 상태를 다시 받아도 확정 반납일은 월요일입니다. 다시 신청할 수 없는 이유는 버튼 아래 문구에서 읽을 수 있습니다. [W3C의 상태 메시지 해설](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)*

## 바로 승인되는 경우는 어떻게 할까

모든 장비가 수동 심사를 받아야 한다는 법은 없습니다. 다음 예약이 없고 연장 한도 안이면 자동 승인한다는 정책이라면, 서버가 승인과 반납일 변경을 확정한 응답에서 바로 금요일을 표시해도 됩니다. 자동화할 지점은 화면 요소를 만드는 일이 아니라 **신청을 승인할 근거가 언제 생기는지**입니다. 수동과 자동이 섞이면 두 경우를 모두 눌러 보아야 ‘완료’라는 한 단어가 잘못된 약속으로 돌아오는 것을 막을 수 있습니다.

## 더 읽기

화면의 장식과 사용자가 실제로 내리는 결정을 구분하는 글은 [기능 중심의 미니멀리즘 · 저자 공유 전문](https://medium.com/@mohitphogat/ui-trends-that-are-actually-happening-and-worth-paying-attention-to-4c632440ba8b), [디자인 시스템과 자동 생성 · 공개 부분](https://michalmalewicz.medium.com/the-end-of-dashboards-and-design-systems-5d98ec9de627), [UI 디자인의 시각적 방향 · 공개 부분](https://michalmalewicz.medium.com/ui-design-direction-2026-2027-2b4b6eb88336)입니다. 입력 의도를 다루는 관점은 [의도를 입력하는 인터페이스 · 공개 부분](https://medium.com/the-tech-notes/apple-just-killed-the-app-store-and-ui-ux-designers-are-panicking-d39c1f0cd1c6), 결과를 따라 읽을 표현 형식은 [결과물 형식으로서의 HTML · 저자 공유 전문](https://generativeai.pub/anthropics-engineer-said-kill-markdown-here-s-what-he-actually-meant-36bee00c0ca2)에서 볼 수 있습니다.

첫 버전의 업무 범위는 [작은 업무용 소프트웨어의 범위](https://blog.startupstash.com/7-boring-micro-saas-ideas-making-2k-month-the-developers-blueprint-8beec91d4cd0), 중요한 동작의 배포 가능성은 [알람 앱의 배포 제약](https://medium.com/design-bootcamp/i-built-an-alarm-app-that-charges-you-for-snoozing-apple-killed-it-in-one-email-682a6516becb), 구성 요소를 유지할 비용은 [오픈소스 웹 도구의 유지 비용 · 공개 부분](https://levelup.gitconnected.com/tailwinds-struggles-are-signs-of-a-collapsing-house-of-cards-df52c1b89c46)에 다른 사례가 있습니다.
