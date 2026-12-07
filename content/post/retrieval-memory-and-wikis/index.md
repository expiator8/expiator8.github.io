---
slug: retrieval-memory-and-wikis
title: "검색할 자료와 미리 정리할 지식을 고르는 기준"
date: 2026-08-26
description: "RAG와 개인 위키를 자료 갱신 빈도, 질문 반복 횟수, 답변 검증 비용으로 비교합니다."
categories: [Software]
tags: [개발 노트]
---


처음 읽는 보고서에서 한 문장을 찾는 일과, 매주 여러 보고서의 같은 지표를 비교하는 일은 다른 작업입니다. 첫 경우에는 최신 원문을 찾는 경로가 짧아야 합니다. 두 번째에는 이미 확인한 정의와 비교 기준을 저장해 두는 편이 반복 작업을 줄일 수 있습니다.

## 질문할 때 찾기와 미리 정리하기

같은 문서에 비슷한 질문을 해도 매 세션 처음부터 문맥을 쌓아야 했던 사례를 소개합니다. 다시 쓸 해석이 있는지에 따라 저장할 단위를 바꿀 수 있습니다. [반복되는 문서 질의](https://ai.plainenglish.io/rag-is-dead-karpathys-llm-wiki-is-the-future-project-explained-2ae6541616cb)

여러 자료를 종합하는 리서치와 책을 이어 읽는 사례로 축적된 페이지가 필요한 경우를 살펴봅니다. 원문 한 곳을 찾는 검색의 효용까지 이 비교로 사라지지는 않습니다. [RAG와 위키에 어울리는 작업](https://pub.towardsai.net/andrej-karpathy-killed-rag-or-did-he-the-llm-wiki-pattern-7824d876e790)

문서를 찾아오는 것, 관련 정보를 유지하는 것, 그 정보로 행동하는 절차를 서로 다른 기능으로 비교합니다. 운영 절차를 자동화할 때는 실행 조건을 따로 기록해야 합니다. [검색·위키·실행 가능한 지식 · 공개 부분](https://ai.gopubby.com/rag-llm-wiki-or-gbrain-how-your-agent-remembers-changes-everything-56829e66725c)

같은 자료 조각을 여러 번 조합하는 비용과 사람이 링크를 갱신하는 비용을 함께 제시합니다. 자주 묻지 않는 주제도 전부 정리하면 관리량이 새로 늘어납니다. [관리 부담을 고려한 개인 위키](https://evoailabs.medium.com/why-andrej-karpathys-llm-wiki-is-the-future-of-personal-knowledge-7ac398383772)

## 저장 방식과 품질 확인하기

데스크톱 앱, 플러그인, 기록 전용 위키 등 입력 자료와 실행 위치가 다른 구현을 비교합니다. 기존 자료 형식 및 사람이 확인할 편집 화면부터 정하면 선택 범위가 줄어듭니다. [여러 LLM 위키 구현 비교](https://blog.stackademic.com/rag-is-dead-llm-wiki-andrej-karpathys-idea-is-what-comes-next-a71fa3c414a4)

PDF, 메모, 북마크로 흩어진 자료에서 이미 본 개념의 관계를 찾는 문제를 다룹니다. 주제가 같은 자료를 연결한 뒤 어떤 원문 문장이 연결을 뒷받침하는지 확인합니다. [연구 노트 위키 사용기](https://pub.towardsai.net/i-used-karpathys-llm-wiki-to-build-a-research-brain-that-updates-itself-ff02dda47335)

프로젝트의 결정과 제약을 새 대화마다 다시 설명하는 문제를 다룹니다. 저장된 모든 대화를 통째로 넣는 방식과 관련 기록을 선별하는 방식의 비용이 다릅니다. [MemPalace의 세션 간 기억 · 공개 부분](https://medium.com/@creativeaininja/mempalace-the-viral-ai-memory-system-that-got-22k-stars-in-48-hours-an-honest-look-and-setup-26c234b0a27b)

원문 연구 자료에서 설명 페이지를 갱신하는 워크플로를 소개합니다. 변경 이력을 사람이 읽을 수 있는 파일로 두면 잘못 정리된 내용을 고치기 쉽습니다. [연구 자료를 누적하는 마크다운 위키](https://medium.com/neuralnotions/andrej-karpathy-stopped-using-ai-to-write-code-hes-using-it-to-build-a-second-brain-instead-cddceadc5df5)

중복 자료를 줄이고 키워드와 벡터 검색 후보를 결합한 뒤 다시 순위를 매기는 구현입니다. 근거 인용이나 답변 보류를 평가해야 그럴듯한 오답을 찾을 수 있습니다. [대규모 RAG와 근거 표시 · 공개 부분](https://levelup.gitconnected.com/building-a-rag-pipeline-for-10m-documents-with-near-zero-hallucination-788e4b5b7f25)
