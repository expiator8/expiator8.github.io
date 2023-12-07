---
slug: agent-workspace-and-skills
title: "코딩 에이전트를 위한 작업 폴더와 스킬 설계"
date: 2026-08-26
description: "자료 보관, 재사용할 절차, 도구 호출을 나누어 에이전트가 실제로 다룰 대상을 명확히 합니다."
categories: [Software]
tags: [개발 노트]
---


같은 이름의 초안 세 개와 최종본 한 개가 한 폴더에 있다면, “문서를 고쳐 줘”라는 요청만으로는 시작점이 정해지지 않습니다. 원자료와 결과물을 구분하고 반복할 절차를 이름 붙이면 사람도 작업을 이어받을 수 있습니다.

## 정보와 도구의 위치

Tolaria의 마크다운 파일, 양방향 링크, 블록 단위 편집을 비교한 글입니다. 파일을 직접 읽는 도구와 사람이 쓰는 편집기가 같은 문서를 공유하는 데 어떤 장단점이 있는지 보여 줍니다. [로컬 우선 노트 앱의 자료 구조](https://kurtis-redux.medium.com/tolaria-the-local-first-open-source-note-app-that-blends-the-best-of-obsidian-and-notion-82a090bc9672)

비슷한 이름의 이전 초안과 최신본이 섞인 상황에서 출발합니다. 파일이 무엇을 담는지와 결과를 어디에 남겨야 하는지를 폴더와 이름에서 읽을 수 있게 합니다. [작업 공간의 파일명과 폴더 · 공개 부분](https://medium.com/artificial-corner/if-you-use-claude-you-need-this-simple-folder-system-f4f89137cf94)

자료를 읽는 도구가 코드 실행 및 여러 형식의 결과물 생성까지 맡는 변화를 살펴봅니다. 결과물에 들어간 내용이 어느 원자료에서 왔는지 확인하는 경로도 함께 점검할 수 있습니다. [NotebookLM과 실행 가능한 결과물](https://medium.com/@mubashirburfat4/notebooklm-just-got-its-biggest-upgrade-ever-heres-what-s-actually-worth-your-time-1997aa4d7dda)

## 반복할 절차와 도구 선택

발표 자료를 만들 때 반복 지침으로 색과 형식을 지정해 결과를 비교한 사용기입니다. 같은 입력을 규칙 적용 전후에 실행하면 바꾸려는 특성이 일관되게 반영되는지 볼 수 있습니다. [같은 입력에 스킬을 적용한 사례 · 공개 부분](https://medium.com/artificial-corner/i-tried-100-claude-skills-these-are-the-best-047f0db71764)

같은 직업군에서도 반복하는 작업이 다르다는 점을 각자 만든 스킬로 보여 줍니다. 자신이 매주 수정하는 부분을 찾아 입력과 완성 조건을 적는 것이 스킬 설계의 출발점입니다. [직접 만든 스킬 사례 · 공개 부분](https://medium.com/artificial-corner/we-built-70-claude-skills-these-are-the-best-f68034e32dbb)

비개발자용 환경에서 제한된 동작을 넘어 코드 작업 환경이 필요했던 사례에서 출발합니다. 스킬을 고를 때 그 절차가 실제로 호출할 파일과 도구부터 확인합니다. [Claude Code용 스킬 실험 · 공개 부분](https://medium.com/artificial-corner/i-tried-33-claude-code-skills-these-are-the-best-daf8caf92a2a)

프로젝트 지침, 도구 제약, 컨텍스트 관리, 검증, 장애 복구를 서로 다른 책임으로 나눠 보는 분석입니다. 플랫폼이 일부를 제공하면 남은 부분의 관측과 비용 부담을 확인합니다. [관리형 에이전트와 직접 운영할 계층](https://medium.com/data-science-collective/anthropic-just-shipped-three-of-the-five-harness-layers-for-managed-agent-and-the-other-two-are-on-14979cb4cf00)

고정 순서의 호출로 시작한 작업에 반복과 도구 선택이 생기는 경우를 다룹니다. 필요한 것이 정해진 파이프라인인지, 결과를 보고 다음 행동을 선택할 실행기인지 판단하는 기준이 됩니다. [Deep Agents와 실행 단계](https://pub.towardsai.net/langchain-just-released-deep-agents-and-it-changes-how-you-build-ai-systems-cc2371b04714)

## 모델이 받는 입력

토큰은 항상 단어 하나와 대응하지 않습니다. 단어 일부와 문장부호도 입력 단위가 될 수 있어 같은 글자 수라도 실제 모델 입력 길이는 달라질 수 있습니다. [토큰과 모델 입력 · 공개 부분](https://pub.towardsai.net/if-you-understand-these-5-ai-terms-youre-ahead-of-90-of-people-c7622d353319)

도구 이름을 외우기 전에 신경망과 언어 모델의 기초 개념을 연결해 읽는 입문 자료입니다. 모델의 예측과 그 예측을 받아 실행하는 소프트웨어의 역할을 구분하는 출발점으로 쓸 수 있습니다. [신경망에서 시작하는 AI 개념 · 공개 부분](https://medium.com/lets-code-future/20-most-important-ai-concepts-explained-in-just-20-minute-b7dd3ad2b506)
