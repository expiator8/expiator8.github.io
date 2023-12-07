---
slug: designing-ai-assisted-interfaces
title: "AI로 만든 화면에 제품의 사용 맥락을 남기는 방법"
date: 2026-11-18
description: "디자인 규칙, 화면 피드백, 평가 입력을 공유해 같은 템플릿으로 수렴하는 문제를 살펴봅니다."
categories: ["Software"]
tags: ["개발 노트"]
---

날씨 관측용 화면에서 가장 급한 정보가 ‘마지막 측정이 몇 분 전이었나’라면, 외부 시안의 환영 문구보다 마지막 측정 시각을 먼저 배치할 이유가 있습니다. 디자인 도구에 색상과 글꼴을 알려 주는 것만으로는 이런 판단이 전달되기 어렵습니다.

## 팀이 이미 무엇을 만들고 있는지 살핍니다

자주 쓰는 화면 하나를 골라 내용의 우선순위, 빈 상태, 입력 실패 때 할 일을 기록합니다. 처음 시안을 만들 때와 고칠 때 같은 자료를 사용하면 시안 간 차이가 장식 때문인지 동작 때문인지 비교할 수 있습니다.

- 팀원들이 따로 도구와 절차를 만들어 온 상황을 조사한 뒤, 공유할 기반을 만들기로 한 사례입니다. [디자인 팀이 작업 방식을 공유한 경험](https://medium.com/tripadvisor/i-spent-two-months-building-an-ai-workflow-for-my-design-team-heres-what-i-actually-learned-663abf48b287)
- 같은 크기의 카드와 어느 서비스에나 어울리는 문구를 예로 들어 제품에 맞춘 시각적 우선순위를 묻습니다. [생성된 화면이 서로 비슷해지는 이유 · 공개 미리보기](https://medium.com/codex/5-things-you-should-do-so-your-web-ui-doesnt-look-ai-generated-3f8123ac31b0)
- Figma에서 가져온 색상·간격·타입 정보는 있어도 생성한 화면은 여전히 비슷했던 경험을 설명합니다. [디자인 지침에서 토큰만으로 부족한 부분 · 공개 미리보기](https://medium.com/design-bootcamp/i-used-design-md-for-30-days-with-claude-code-heres-what-actually-changed-9bf9d659ace8)
- 도입부는 설명 문장에서 도식 초안을 만드는 도구를 소개합니다. 팀의 실제 단계와 예외가 도표에 남았는지 비교할 수 있습니다. [문장으로 흐름도를 만드는 도구 · 공개 미리보기](https://ai.plainenglish.io/10-ai-tools-everyone-will-be-using-in-six-months-but-almost-nobodys-found-yet-735a5471ea22)
- 커뮤니티가 추천한 영상으로 후보를 제한한 서비스를 예로 들어 인터페이스가 같더라도 입력 데이터의 출처가 결과를 바꾼다는 점을 보여줍니다. [추천에 사용할 데이터부터 고르는 사례 · 공개 미리보기](https://www.towardsdeeplearning.com/andrej-karpathy-got-sick-of-youtube-slop-so-he-built-a-hackertube-88b0c0e190d5)

## 화면에 드러나는 상태와 테스트 입력

도구의 기능 이름이 바뀌면 기존 작업이 어느 화면에 있는지부터 확인합니다. 화면에 지표를 더할 때도 사용자가 그 값을 보고 내릴 판단이 무엇인지 정해야 합니다.

- 대화와 코딩 탭에서 세션을 어떻게 정리하는지 화면 변화에 초점을 둔 글입니다. [데스크톱 앱에서 작업 위치가 바뀐 사례 · 공개 미리보기](https://uxplanet.org/anthropic-just-shipped-claude-2-0-bbb46a9c1383)
- 제품 별칭으로 유통되는 표현과 실제 앱에서 달라진 동작을 나눠 설명합니다. 모델 버전을 확인할 때는 별도 근거가 필요합니다. [제품의 별칭과 실제 화면 변경 · 공개 미리보기](https://medium.com/ai-engineering-simplified/8-claude-2-0-features-that-change-how-you-work-most-people-still-use-claude-the-old-way-aa960eea2b1a)
- 작성자가 입력창 앞에 진행 중인 세션의 지표를 노출한 예를 들어 확장 UI의 쓰임을 설명합니다. [세션 지표를 입력창 가까이 두는 확장 · 공개 미리보기](https://uxplanet.org/5-new-claude-mods-that-will-change-how-you-work-618fa55bc7db)
- 같은 일반 이미지 요청과 동일한 수정 요청을 여러 도구에 주고, 생성 결과와 게시 규칙을 나누어 비교합니다. [이미지 도구를 같은 입력으로 비교하기 · 공개 미리보기](https://generativeai.pub/best-uncensored-ai-image-generators-what-four-tools-actually-allow-d90ccbe73919)
- 예상 가능한 제안만 반복하는 도구에 다른 발상 방식의 지시를 추가한 사례입니다. 제안의 다양성과 실제 쓸 수 있는 후보 수는 각각 비교해 볼 수 있습니다. [아이디어 발산을 위한 스킬 실험 · 공개 미리보기](https://medium.com/data-science-collective/how-to-use-claude-adhd-skill-better-than-99-of-people-9876934d8548)
