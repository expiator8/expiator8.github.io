---
slug: designing-ai-assisted-interfaces
title: "AI로 만든 화면에 제품의 사용 맥락을 남기는 방법"
date: 2026-11-18
description: "디자인 규칙, 화면 피드백, 평가 입력을 공유해 같은 템플릿으로 수렴하는 문제를 살펴봅니다."
categories: ["Software"]
tags: ["개발 노트"]
---

온실 대시보드가 **현재 21.4°C**를 초록색으로 보여 줍니다. 운영자는 창문을 그대로 둬도 된다고 판단합니다. 그런데 그 값이 15분 전 센서가 마지막으로 보낸 온도라면 숫자도 색도 틀린 인상을 줍니다. 생성 도구에 색상·글꼴·간격을 정확히 전달해도, 어떤 숫자를 ‘현재’로 불러야 하는지는 도구가 정할 수 없습니다.

## 화면이 대답할 질문부터 적습니다

온실 담당자가 알고 싶은 것은 ‘값이 몇 도인가’, ‘언제 측정했나’, ‘지금 믿고 행동해도 되나’입니다. 이 예제에서는 센서가 1분마다 측정하고, 마지막 측정 후 **2분 이상** 지나면 갱신 지연으로 표시한다고 정합니다. 2분은 이 예제의 제품 정책입니다. 장비 주기와 작업 위험이 다르면 경계도 달라집니다.

센서가 기록한 `measured_at`과 웹 서버가 응답을 받은 시각은 분리합니다. 브라우저가 10시 10분에 요청을 성공시켜도 응답에 담긴 측정이 10시 4분 것이면 오래된 값입니다. 반대로 요청 한 번이 실패해도 직전에 본 값의 측정 시각까지 지워지지는 않습니다.

| 관찰한 상황 | 화면에서 읽을 수 있어야 할 문장 |
|---|---|
| 10:10 현재, 최근 측정 10:09 | 21.4°C · 10:09 측정 |
| 10:10 현재, 최근 측정 10:08 | 갱신 지연 · 마지막 21.4°C · 10:08 측정 |
| 최근 요청 실패, 저장된 값 있음 | 연결 확인 필요 · 마지막 측정값과 시각 · 다시 시도 |
| 아직 한 건도 받은 적 없음 | 측정값을 기다리는 중 |

온도가 0°C인 경우도 유효한 측정입니다. 값이 없는 상태를 숫자 0으로 저장하거나, 화면에서 단순히 값의 참·거짓으로 판단하면 추운 아침의 정상 데이터를 지워 버리게 됩니다.

## 디자인 지침을 장면 세 개로 바꿉니다

생성 도구에 “깔끔한 카드 UI”만 요청하면 큰 숫자와 초록 점이 반복되기 쉽습니다. 대신 **정상 수신**, **측정 지연**, **연결 실패**에서 보여 줄 순서와 조작을 함께 줍니다. 정상일 때는 온도와 시각, 지연일 때는 ‘마지막’이라는 말과 측정 시각, 연결 실패일 때는 재시도 버튼이 앞에 옵니다. 시안에서 색을 지워도 이 세 장면이 구분되어야 합니다. [WCAG 색 사용 기준](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)

실패 후 이전 값을 숨기면 운영자는 마지막 관측조차 알 수 없습니다. 반대로 큰 숫자를 그대로 두고 작은 경고만 붙이면 지금도 그 값이 맞는 것으로 읽힐 수 있습니다. 오래된 온도는 ‘마지막 측정’이라는 이름 아래 두고, 현재 상태를 먼저 읽게 하는 이유입니다. 비동기 재시도 결과는 초점을 옮기지 않아도 보조 기술에 전달되도록 상태 메시지로 제공할 수 있습니다. 매초 바뀌는 경과 시간까지 계속 읽어 주면 핵심 안내가 묻히므로 전환된 상태와 결과를 구분합니다. [WCAG 상태 메시지](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)

![정상 수신, 갱신 지연, 연결 실패일 때 마지막 측정값을 다르게 표시한 온실 화면 예시](/img/development-notes/greenhouse-readings.webp)

*상태 이름과 측정 시각을 함께 표시하면 색을 보지 않아도 현재 값과 마지막으로 받은 값을 구분할 수 있습니다.*

## 디자인 검토를 상태 전환으로 해봅니다

10시 8분의 마지막 측정을 넣고 화면 시계를 10시 9분 59초에서 10시 10분으로 넘깁니다. 새 응답이 없어도 지연 문구가 나타나야 합니다. 다음 요청을 실패시켜 재시도 동작을 확인하고, 재시도에서 10시 10분의 새 값을 받은 뒤 뒤늦은 10시 7분 응답을 전달합니다. 마지막 화면은 새 측정값을 유지해야 합니다.

시안 한 장에서는 늦게 도착한 응답과 최신 측정이 서로 다를 수 있다는 문제가 보이지 않습니다. 디자인 파일에 이 순서와 기대 문구를 함께 남기면 디자이너, 구현자, 생성 도구가 같은 실패 장면을 다시 구성할 수 있습니다.

## 함께 읽은 글

- **작업 맥락과 디자인 규칙**  [디자인 팀이 작업 방식을 공유한 경험](https://medium.com/tripadvisor/i-spent-two-months-building-an-ai-workflow-for-my-design-team-heres-what-i-actually-learned-663abf48b287) · [생성된 화면이 서로 비슷해지는 이유 · 공개 미리보기](https://medium.com/codex/5-things-you-should-do-so-your-web-ui-doesnt-look-ai-generated-3f8123ac31b0) · [디자인 지침에서 토큰만으로 부족한 부분 · 공개 미리보기](https://medium.com/design-bootcamp/i-used-design-md-for-30-days-with-claude-code-heres-what-actually-changed-9bf9d659ace8) · [문장으로 흐름도를 만드는 도구 · 공개 미리보기](https://ai.plainenglish.io/10-ai-tools-everyone-will-be-using-in-six-months-but-almost-nobodys-found-yet-735a5471ea22) · [추천에 사용할 데이터부터 고르는 사례 · 공개 미리보기](https://www.towardsdeeplearning.com/andrej-karpathy-got-sick-of-youtube-slop-so-he-built-a-hackertube-88b0c0e190d5)
- **상태와 도구 평가**  [데스크톱 앱에서 작업 위치가 바뀐 사례 · 공개 미리보기](https://uxplanet.org/anthropic-just-shipped-claude-2-0-bbb46a9c1383) · [제품의 별칭과 실제 화면 변경 · 공개 미리보기](https://medium.com/ai-engineering-simplified/8-claude-2-0-features-that-change-how-you-work-most-people-still-use-claude-the-old-way-aa960eea2b1a) · [세션 지표를 입력창 가까이 두는 확장 · 공개 미리보기](https://uxplanet.org/5-new-claude-mods-that-will-change-how-you-work-618fa55bc7db) · [이미지 도구를 같은 입력으로 비교하기 · 공개 미리보기](https://generativeai.pub/best-uncensored-ai-image-generators-what-four-tools-actually-allow-d90ccbe73919) · [아이디어 발산을 위한 스킬 실험 · 공개 미리보기](https://medium.com/data-science-collective/how-to-use-claude-adhd-skill-better-than-99-of-people-9876934d8548)
