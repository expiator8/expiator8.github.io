---
slug: ai-document-evaluation
title: "문서를 읽는 AI는 무엇을 맞혀야 할까?"
date: 2026-11-12
description: "입력 단위, 근거 위치, 구조화된 출력과 로컬 모델 평가를 작은 문서 처리 예시로 연결합니다."
categories: [Software]
tags: [개발 노트]
---

공연 안내문에는 “4월 3일, 동관”이라고 쓰여 있고, 두 번째 쪽 아래 정정란에는 “날짜를 4월 4일로 변경합니다”라고 적혀 있습니다. 한 모델은 날짜와 장소를 모두 추출했지만 첫 쪽을 골랐습니다. 다른 모델은 최종 날짜를 맞혔지만 근거를 제시하지 못했습니다. 무엇을 ‘정답’으로 셀까요?

## 먼저 사람이 정답을 만들 수 있는가

아래 네 건은 평가 방법을 설명하기 위해 만든 작은 자료입니다. 공지의 마지막 정정이 우선하고, 확인할 수 없는 값은 비우기로 합니다.

| 입력 문서 | 최종 날짜 | 장소 | 확인할 근거 |
| --- | --- | --- | --- |
| A. 본문에 ‘4월 3일, 동관’ | 4월 3일 | 동관 | 본문 첫 쪽 |
| B. A와 같고 둘째 쪽에 날짜 정정 | 4월 4일 | 동관 | 날짜는 정정란, 장소는 첫 쪽 |
| C. ‘4월 4일, 장소 추후 공지’ | 4월 4일 | 미확정 | 빈 장소를 추측하지 않음 |
| D. 같은 표에 오전·오후 두 공연 | 각 행의 날짜 | 각 행의 장소 | 다른 행의 장소를 붙이지 않음 |

문서 B에는 필드마다 다른 근거가 있습니다. 응답에 문서 번호 하나만 남기면 무슨 쪽에서 어떤 값을 읽었는지 확인할 수 없습니다. 문서 D에서 두 행의 날짜와 장소를 각각 맞혀도 공연 간 짝을 뒤바꾸면 추출에는 실패한 것입니다.

## 구조를 검사한 뒤 사실을 검사하기

한 공연을 JSONL 한 줄로 기록한다면 B의 결과는 다음과 같이 표현할 수 있습니다. 아래 날짜는 예시 문서의 연도가 2026년으로 확인됐다는 가정입니다.

```json
{"doc":"B","date":"2026-04-04","venue":"동관","datePage":2,"venuePage":1}
```

각 줄이 독립된 JSON 값인지, 필수 필드가 있는지, 미확정 장소로 `null`을 허용할지를 먼저 검사합니다. 그다음 사람의 답과 날짜·장소·근거 위치를 비교합니다. `"date":"2026-04-03"`도 형식상 맞는 문자열이므로 JSON 파싱 성공만으로 정정 공지 처리가 검증되지는 않습니다. [JSON Lines 형식](https://jsonlines.org/) · [JSON Schema의 객체 속성과 필수 필드](https://json-schema.org/understanding-json-schema/reference/object)

서로 다른 모델을 시험할 때는 같은 문서, 동일한 출력 정의, 같은 근거 판정 기준을 줍니다. 결과표에는 형식 오류 수, 날짜 오류 수, 정보가 없는데 장소를 채운 횟수, 근거 페이지 오류 수를 나눠 적습니다. 응답 시간을 비교할 때는 모델 호출만 잰 것인지 문서 파싱과 검색까지 포함한 것인지도 적습니다. 네 건에서 모두 맞힌 결과는 이 네 예시를 통과했다는 뜻입니다. 운영 정확도를 추정하려면 실제 문서 유형과 빈도를 반영한 독립 표본이 더 필요합니다.

## 틀린 답을 수정할 곳 찾기

둘째 쪽이 검색 결과에 없었다면 문서 분할이나 검색 경로부터 봅니다. 정정란까지 모델에 전달됐는데도 첫 날짜를 골랐다면 우선순위 규칙이나 출력 판정을 봅니다. 원본에 장소가 없다면 모델 변경보다 ‘미확정’을 표시하는 화면이 필요한 경우입니다. 로컬 모델 선택에서도 속도와 메모리 외에 이 세 실패가 얼마나 자주 생기는지 따로 봅니다. 생성 문서나 이미지를 입력으로 받는 경우에는 내용 추출과 출처·이용 조건 확인도 별개의 작업입니다.

## 함께 읽은 글

- **레코드와 근거 구조**  [JSONL을 쓰는 이유 · 미리보기](https://levelup.gitconnected.com/jsonl-the-format-we-didnt-know-we-needed-405e3ed407ab) · [복잡한 문서의 출력 형식 · 미리보기](https://aiadvances.org/how-to-accurately-extract-everything-from-documents-using-ai-cf12d0125238) · [문서 간 관계와 지식 그래프 · 미리보기](https://levelup.gitconnected.com/structuring-40-million-documents-into-an-agentic-knowledge-graph-92010e609dfa)
- **모델과 실행 환경**  [로컬 자료를 활용하는 에이전트 시스템 · 미리보기](https://medium.com/data-science-collective/a-step-by-step-guide-for-developing-your-personal-agentic-system-24c6cd6fa849) · [기계학습 입문 · 미리보기](https://pub.towardsai.net/machine-learning-explained-like-youre-10-b1721023e37c) · [Mac mini의 로컬 모델 비교 · 미리보기](https://medium.com/macoclock/i-tried-100-llms-on-m4-mac-mini-these-9-are-insane-772306e6eca3) · [macOS에서 로컬 모델 활용 · 미리보기](https://medium.com/macoclock/macos-27-has-a-hidden-llm-inside-10-amazing-things-you-can-do-with-it-44a28d8cc042)
- **구조화된 판단과 이미지**  [형식이 정해진 모델 출력과 의사결정](https://medium.com/@unicodeveloper/the-ultimate-guide-to-jev-the-new-frontier-ai-for-faster-decisions-acd78e5f4c56) · [이미지 변환 모델과 결과물의 이용 조건 · 미리보기](https://medium.com/@halfjourney/ai-is-already-making-images-of-things-that-never-happened-and-you-barely-notice-1a4f0cbe9bbe)
