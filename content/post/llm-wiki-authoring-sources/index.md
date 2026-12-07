---
slug: llm-wiki-authoring-sources
title: "LLM 위키에 원문과 해석을 함께 남기는 방법"
date: 2026-07-02
description: "원본 자료, AI가 정리한 페이지, 문서 간 관계를 따로 보관하는 여러 구현을 살펴봅니다."
categories: [Software]
tags: [개발 노트]
---


논문 두 편에서 서로 다른 수치를 발견했을 때 요약 숫자 하나만 남겨 두면 나중에 어느 쪽의 조건이 달랐는지 알기 어렵습니다. 원문은 보존하고, 비교 결과는 고칠 수 있는 별도 페이지에 적고, 각 주장에 원문의 위치를 연결하면 다음 질문을 그 자리에서 시작할 수 있습니다.

## 자료를 넣고 다시 읽는 경로

자료를 추가하고 연결하고 질의하는 동작을 명령으로 구분한 예입니다. 메모가 어떤 근거에서 나왔는지 질문하는 절차도 별도 작업으로 둡니다. [개인 위키 수집 명령](https://medium.com/@tahirbalarabe2/build-an-ai-second-brain-llm-wiki-pattern-with-claude-code-and-obsidian-fc41cc213d50)

PDF를 대화마다 다시 올리는 경험을 출발점으로, 사람이 보는 편집기와 자료를 정리하는 도구의 역할을 나눕니다. [Obsidian과 Claude로 만든 위키 · 공개 부분](https://pub.towardsai.net/llm-wiki-obsidian-claude-tutorial-87b0dc0872c4)

회의 메모와 문서를 함께 저장할 때 개체와 관계의 유형을 기입하면 에이전트가 같은 자료를 다른 세션에서 다시 해석할 수 있습니다. [형식이 있는 지식 그래프](https://medium.com/@senol.isci/build-an-llm-wiki-for-your-ai-agents-b993af38d7c4)

개발 문서, 설계 결정, 회고를 개인 위키의 다른 자료와 함께 관리한 예입니다. 결론을 남길 때 선택 이유와 적용 범위도 적어 두면 이후 변경을 해석하기 쉽습니다. [개발자의 결정 기록과 위키 · 공개 부분](https://medium.com/@roanmonteiro/building-a-complete-personal-harness-llm-wiki-developers-second-brain-in-obsidian-d7b61c7398ff)

프로젝트 전체를 한 번에 읽히기 어려운 문제에서 출발해 문서와 코드의 관계를 별도 표현으로 보관하는 도구를 소개합니다. [폴더를 검증 가능한 지식 그래프로 만들기 · 공개 부분](https://medium.com/agentic-builders/how-to-use-lat-md-turn-any-folder-into-a-validated-knowledge-graph-8cffac54ceaa)

## 얼마나 코드로 고정할까

같은 작업을 파이썬 패키지와 하나의 마크다운 지침으로 구현한 비교입니다. 재현되어야 하는 처리와 에이전트가 자료마다 판단해도 되는 부분을 나눠 볼 수 있습니다. [패키지와 지침 파일로 만든 같은 위키](https://pub.towardsai.net/i-built-karpathys-llm-wiki-twice-once-as-code-once-as-a-md-heres-what-each-one-gives-up-08b31170999a)

원자료를 넣고 질문을 받는 동작 외에, 오래되거나 연결이 깨진 페이지를 확인하는 점검을 별도로 둔 구현입니다. 문서의 유지비를 수집 단계에서부터 고려합니다. [수집·질의·점검 명령](https://medium.com/@k.balu124/i-used-karpathys-llm-wiki-to-build-a-knowledge-base-that-maintains-itself-with-ai-df968e4f5ea0)

코드 저장소를 입력으로 받아 사용자 문서와 내부 문서를 작성한 실험입니다. 같은 구현에서도 읽는 사람에 따라 설명해야 할 책임과 사용법이 달라집니다. [저장소에서 위키 생성](https://medium.com/@k.balu124/how-i-turned-andrej-karpathys-llm-wiki-into-a-tool-that-writes-wiki-s-from-code-cfb7f73afa52)

문서를 매번 다시 조합하는 대신 미리 연결된 페이지를 만드는 구조를 분석합니다. 무엇을 개별 문서로 취급하고 어떤 연결을 허용하는지가 후속 질문의 경로를 결정합니다. [지식 페이지의 스키마](https://medium.com/data-science-collective/the-schema-is-the-product-an-architectural-reading-of-karpathys-llm-wiki-abf2fbb838c8)
