---
slug: llm-wiki-authoring-sources
title: "LLM 위키에 원문과 해석을 함께 남기는 방법"
date: 2026-07-02
description: "원본 자료, AI가 정리한 페이지, 문서 간 관계를 따로 보관하는 여러 구현을 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---

LLM 위키는 원문 자료를 모아 두고, LLM이 그 자료를 읽어 정리한 페이지를 쌓아 가는 지식 저장소입니다. 이런 위키에서 수문 관측기에 달 온도 센서의 정확도를 찾았더니 ‘오차 ±0.2°C’라고 적혀 있었다고 합시다. 구매 담당자는 영하에서도 이 정확도가 보장된다고 이해했습니다. 알고 보니 20°C에서만 유효한 수치였습니다. 이 문제는 원문 링크를 더 많이 붙인다고 해결되지 않습니다. 위키의 주장이 **어떤 조건의 어떤 숫자를 주장하는지**까지 원문의 해당 위치에 연결해야 합니다.

## 주장 한 줄을 원문의 단위로 쪼개기

위키에 적을 주장은 한 줄마다 근거 위치와 허용되는 해석을 붙여 쪼갭니다. 다음은 기기 이름과 수치를 가정해 만든 예시입니다. 원문 A는 제조사 사양표이고, 원문 B는 별도로 진행한 저온 시험 기록입니다. 두 자료는 그대로 보존하고, 쓰임새가 다른 숫자를 한 칸에 합치지 않습니다.

|위키에 쓸 내용|근거로 가리킬 위치|허용되는 해석|
|---|---|---|
|20°C에서 사양상 허용 오차 ±0.2°C|A, 2쪽 ‘정확도’ 행과 그 각주|명시된 시험 조건에서 제조사가 제시한 범위|
|−10°C에서 수행한 반복 시험의 편차가 −0.7~+0.7°C|B, ‘저온 시험’ 표의 최솟값·최댓값|해당 표본에서 관찰된 범위|
|−10°C에서 보장되는 최대 오차|확인된 근거 없음|구매 조건 판단을 보류하고 추가 사양 요청|

두 번째 행의 값을 줄여서 ‘±0.7°C’라고 쓰더라도 ‘사양 범위’라는 라벨을 붙이면 안 됩니다. 이 값은 시험한 표본에서 관찰한 범위일 뿐이어서, 표본 수를 늘리면 더 큰 편차를 만날 수 있습니다. ‘상온과 저온에서 오차가 다르다’는 한 문장을 쓸 때도 두 값의 측정 방식과 조건이 다르다는 단서를 함께 보관해야 나중에 다시 검토할 수 있습니다.

## 위키가 갱신될 때 원문은 어디에 남는가

원문은 위키 페이지와 따로 보관하고, 위키 페이지에는 원문 속 정확한 위치를 적습니다. 원문 파일 이름에는 발행일이나 판본을 붙입니다. 설명 페이지에는 관측 조건, 주장, 자료 이름과 표의 위치를 한 줄에 둡니다. 자료가 마크다운이라면 제목이나 특정 블록에 직접 연결할 수 있습니다. PDF라면 쪽수와 표 제목까지 적어 둡니다. 링크가 열린다고 해서 그 숫자를 바로 찾을 수 있는 것은 아니기 때문입니다. [Obsidian에서 제목과 블록 연결하기](https://help.obsidian.md/links)

제조사가 개정판을 보내 영하의 보증 범위를 명시했다면 A를 덮어쓰지 않고 A2를 추가합니다. 이때 위키에서 고칠 곳은 표의 세 번째 행입니다. 저온 시험 B의 관찰값은 그 시점의 기록이므로 새 사양에 맞춰 고쳐 쓰지 않습니다. 이렇게 관리하면 결론 페이지가 바뀌었을 때, 어떤 원문이 추가돼 어느 판단이 바뀌었는지 변경 이력으로 설명할 수 있습니다.

## 문서 수가 열 배가 되면 무엇을 자동화할까

문서가 늘어나면 형식 검사는 코드로 자동화하고, 해석 검사는 따로 떼어 확인합니다. 링크 대상이 있는지, 단위 칸과 출처 위치가 비어 있지 않은지는 코드로 반복해 검사하기 쉽습니다. 반면 ‘관찰 범위’라고 쓴 문장을 ‘보장 범위’로 바꿔 써도 되는지는 문맥을 읽어야 판단할 수 있습니다. 예를 들어 저온 시험 B의 문장만 떼어 모델에 주고, “이 센서는 영하에서 언제나 ±0.7°C인가?”라고 물어봅니다. 기대하는 답은 이 기록만으로는 보증 범위를 정할 수 없다는 설명과 B의 위치입니다. 링크 검사와 해석 검사를 분리해 두어야, 실패했을 때 둘 중 어디를 고칠지 정할 수 있습니다.

결국 LLM 위키에 원문과 해석을 함께 남긴다는 것은, 주장 한 줄마다 어느 원문의 어느 위치에서 어떤 조건으로 나온 숫자인지를 적어 두는 일입니다. 그래야 원문이 개정되거나 문서가 늘어나도 무엇을 고치고 무엇을 그대로 둘지 판단할 수 있습니다.

## 더 읽기

코드와 마크다운 지침으로 같은 위키를 구현한 비교는 [패키지와 지침 파일로 만든 같은 위키](https://pub.towardsai.net/i-built-karpathys-llm-wiki-twice-once-as-code-once-as-a-md-heres-what-each-one-gives-up-08b31170999a)입니다. 자료를 수집하고 갱신하는 경로는 [개인 위키 수집 명령](https://medium.com/@tahirbalarabe2/build-an-ai-second-brain-llm-wiki-pattern-with-claude-code-and-obsidian-fc41cc213d50), [Obsidian과 Claude로 만든 위키 · 공개 부분](https://pub.towardsai.net/llm-wiki-obsidian-claude-tutorial-87b0dc0872c4), [수집·질의·점검 명령](https://medium.com/@k.balu124/i-used-karpathys-llm-wiki-to-build-a-knowledge-base-that-maintains-itself-with-ai-df968e4f5ea0), 개발 기록으로의 응용은 [개발자의 결정 기록과 위키 · 공개 부분](https://medium.com/@roanmonteiro/building-a-complete-personal-harness-llm-wiki-developers-second-brain-in-obsidian-d7b61c7398ff)과 [저장소에서 위키 생성](https://medium.com/@k.balu124/how-i-turned-andrej-karpathys-llm-wiki-into-a-tool-that-writes-wiki-s-from-code-cfb7f73afa52)에서 확인할 수 있습니다.

어떤 대상과 관계를 문서로 표현할지 정할 때는 [형식이 있는 지식 그래프](https://medium.com/@senol.isci/build-an-llm-wiki-for-your-ai-agents-b993af38d7c4), [폴더를 검증 가능한 지식 그래프로 만들기 · 공개 부분](https://medium.com/agentic-builders/how-to-use-lat-md-turn-any-folder-into-a-validated-knowledge-graph-8cffac54ceaa), [지식 페이지의 스키마](https://medium.com/data-science-collective/the-schema-is-the-product-an-architectural-reading-of-karpathys-llm-wiki-abf2fbb838c8)가 도움이 됩니다.
