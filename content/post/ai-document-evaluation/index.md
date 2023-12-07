---
slug: ai-document-evaluation
title: "문서를 읽는 AI는 무엇을 맞혀야 할까?"
date: 2026-11-12
description: "입력 단위, 근거 위치, 구조화된 출력과 로컬 모델 평가를 작은 문서 처리 예시로 연결합니다."
categories: [Software]
tags: [개발 노트]
---

공연 안내문에서 날짜와 장소를 뽑는 기능을 생각해 봅니다. ‘이 문서를 요약해 줘’의 답은 자연스럽게 읽혀도 장소가 바뀐 사실을 놓칠 수 있습니다. 기능을 검증하려면 문서에서 찾아야 할 값, 답의 근거가 되는 위치, 정보가 없을 때의 동작을 먼저 정해야 합니다.

## 입력을 잘라 읽고 근거를 보관하기

안내문 한 건을 JSONL 한 줄로 저장하면 한 줄씩 읽어 처리하고 실패한 건만 다시 시도하기 쉽습니다. 줄 자체가 레코드의 경계이므로 문자열 속 줄바꿈은 JSON 문자열의 이스케이프 규칙에 맞춰야 합니다. 여러 열이 있는 시간표에서는 올바른 값만큼 어떤 행·열에서 나왔는지도 중요합니다. 문서 추출 글은 출력 형식과 레이아웃 사이의 관계를, 지식 그래프 사례는 원자료에 이미 존재하는 연결을 활용하는 방법을 소개합니다. [JSONL을 쓰는 이유 · 미리보기](https://levelup.gitconnected.com/jsonl-the-format-we-didnt-know-we-needed-405e3ed407ab) · [복잡한 문서의 출력 형식 · 미리보기](https://aiadvances.org/how-to-accurately-extract-everything-from-documents-using-ai-cf12d0125238) · [문서 간 관계와 지식 그래프 · 미리보기](https://levelup.gitconnected.com/structuring-40-million-documents-into-an-agentic-knowledge-graph-92010e609dfa)

도구를 써서 답을 찾는 에이전트에게는 문서를 읽는 권한과 원자료를 바꾸는 권한을 구분해야 합니다. 정확한 페이지를 찾았지만 날짜를 읽지 못한 경우와 다른 문서를 찾은 경우도 구분해 기록합니다. 기계학습의 입문 개념과 로컬 자료로 에이전트 시스템을 구성하는 글을 함께 읽으면 모델 자체가 배운 규칙과 실행 중 검색한 자료를 구별하기 좋습니다. [로컬 자료를 활용하는 에이전트 시스템 · 미리보기](https://medium.com/data-science-collective/a-step-by-step-guide-for-developing-your-personal-agentic-system-24c6cd6fa849) · [기계학습 입문 · 미리보기](https://pub.towardsai.net/machine-learning-explained-like-youre-10-b1721023e37c)

## 모델의 크기 대신 실제 입력으로 비교하기

메모리가 제한된 기기에서는 같은 다섯 문서를 주고 정확한 필드 수, 첫 결과가 나올 때까지의 시간, 동시에 처리할 수 있는 건수를 비교합니다. 데이터가 외부로 나갈 수 없는 요구가 있다면 도구 호출과 로그의 경로까지 확인합니다. 로컬 모델 비교와 macOS 모델 활용 글의 사용 환경·가용 기능은 작성자가 사용한 기기와 버전을 전제로 읽습니다. [Mac mini의 로컬 모델 비교 · 미리보기](https://medium.com/macoclock/i-tried-100-llms-on-m4-mac-mini-these-9-are-insane-772306e6eca3) · [macOS에서 로컬 모델 활용 · 미리보기](https://medium.com/macoclock/macos-27-has-a-hidden-llm-inside-10-amazing-things-you-can-do-with-it-44a28d8cc042)

분류 결과가 몇 가지 정해진 상태 중 하나여야 하는 경우에는 정해진 형식의 결정을 출력하는 접근이 후보가 됩니다. 정답을 고를 수 없는 입력도 평가 집합에 포함해야 합니다. 원문이 제품에 대해 제시하는 성능 수치는 다른 환경에 그대로 적용할 수 없습니다. [형식이 정해진 모델 출력과 의사결정](https://medium.com/@unicodeveloper/the-ultimate-guide-to-jev-the-new-frontier-ai-for-faster-decisions-acd78e5f4c56)

결과물이 이미지라면 자연스러워 보이는지와 원자료를 사실대로 나타내는지도 분리해서 봐야 합니다. 생성 이미지에 다른 모델과 추가 학습 가중치를 적용한 사례는 결과를 공유하거나 제품에 넣기 전에 모델과 가중치의 이용 조건, 생성 사실의 표시 방법을 함께 점검할 이유를 보여 줍니다. [이미지 변환 모델과 결과물의 이용 조건 · 미리보기](https://medium.com/@halfjourney/ai-is-already-making-images-of-things-that-never-happened-and-you-barely-notice-1a4f0cbe9bbe)
