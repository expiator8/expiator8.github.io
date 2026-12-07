---
slug: ai-document-evaluation
title: "문서를 읽는 AI는 무엇을 맞혀야 할까?"
date: 2026-11-12
description: "입력 단위, 근거 위치, 구조화된 출력과 로컬 모델 평가를 작은 문서 처리 예시로 연결합니다."
categories: [Software]
tags: [개발 노트]
---

공연 안내문 첫 쪽에는 “4월 3일, 동관”이라고 쓰여 있고, 두 번째 쪽 아래 정정란에는 “날짜를 4월 4일로 변경합니다”라고 적혀 있습니다. 한 모델은 날짜와 장소를 모두 추출했지만 날짜를 첫 쪽에서 골랐습니다. 다른 모델은 최종 날짜를 맞혔지만 어디서 읽었는지 근거를 제시하지 못했습니다. 무엇을 ‘정답’으로 세야 할까요?

## 먼저 사람이 정답을 만들 수 있는가

모델을 비교하기 전에 사람이 문서마다 정답과 근거 위치를 정할 수 있어야 합니다. 아래 네 건은 평가 방법을 설명하려고 만든 작은 자료입니다. 공지의 마지막 정정이 우선하고, 확인할 수 없는 값은 비우기로 합니다.

| 입력 문서 | 최종 날짜 | 장소 | 확인할 근거 |
| --- | --- | --- | --- |
| A. 본문에 ‘4월 3일, 동관’ | 4월 3일 | 동관 | 본문 첫 쪽 |
| B. A와 같고 둘째 쪽에 날짜 정정 | 4월 4일 | 동관 | 날짜는 정정란, 장소는 첫 쪽 |
| C. ‘4월 4일, 장소 추후 공지’ | 4월 4일 | 미확정 | 빈 장소를 추측하지 않음 |
| D. 같은 표에 오전·오후 두 공연 | 각 행의 날짜 | 각 행의 장소 | 다른 행의 장소를 붙이지 않음 |

문서 B는 필드마다 근거 위치가 다릅니다. 날짜는 둘째 쪽 정정란에서, 장소는 첫 쪽에서 읽어야 합니다. 응답에 문서 번호 하나만 남기면 어느 쪽에서 어떤 값을 읽었는지 확인할 수 없습니다. 문서 D에서는 두 행의 날짜와 장소를 각각 맞혀도, 오전 공연에 오후 장소를 붙이는 식으로 짝을 뒤바꾸면 추출에 실패한 것입니다.

문서 D의 날짜 칸이 병합 셀이라 아래 두 행에 걸쳐 있고, 오전 행은 ‘동관’, 오후 행은 ‘서관’이라고 가정해 봅시다. 텍스트만 뽑으면 둘째 행의 날짜 칸이 비어, 그 빈칸이 ‘같은 날’인지 ‘공연일 미정’인지 구분하기 어렵습니다. Umair Ali Khan은 [복잡한 문서를 추출할 때의 출력 형식을 다룬 글](https://aiadvances.org/how-to-accurately-extract-everything-from-documents-using-ai-cf12d0125238)에서, 여러 줄에 걸친 구매 주문서의 머리글을 보존하려고 HTML의 `rowspan`(여러 행에 걸친 셀)과 `colspan`(여러 열에 걸친 셀)을 지정합니다. 이 방식을 공연표에 적용하면, 먼저 파서가 날짜 셀의 `rowspan="2"`를 보존했는지 검사할 수 있습니다. 그다음 오전·동관과 오후·서관 두 기록에 같은 날짜가 들어갔는지 확인합니다. 이렇게 나눠 보면, 오류가 병합된 표를 행 단위로 펼칠 때 생겼는지 공연별 레코드를 만들 때 생겼는지 구분할 수 있습니다.

## 구조를 검사한 뒤 사실을 검사하기

채점은 두 단계로 나눕니다. 먼저 출력이 정해진 형식을 지켰는지 보고, 그다음 값과 근거가 맞는지 봅니다. 공연 하나를 JSONL(한 줄에 JSON 값 하나씩 쓰는 형식) 한 줄로 기록한다면 문서 B의 결과는 다음과 같이 표현할 수 있습니다. 아래 날짜는 예시 문서의 연도가 2026년으로 확인됐다는 가정입니다.

```json
{"doc":"B","date":"2026-04-04","venue":"동관","datePage":2,"venuePage":1}
```

첫 단계에서는 각 줄이 독립된 JSON 값인지, 필수 필드가 있는지, 장소가 미확정일 때 `null`을 허용할지를 검사합니다. 둘째 단계에서는 사람이 정한 답과 날짜·장소·근거 위치를 비교합니다. 정정 전 날짜인 `"date":"2026-04-03"`도 형식으로는 올바른 문자열입니다. 그래서 JSON 파싱에 성공했다고 해서 모델이 정정 공지를 반영했다는 뜻은 아닙니다. [JSON Lines 형식](https://jsonlines.org/) · [JSON Schema의 객체 속성과 필수 필드](https://json-schema.org/understanding-json-schema/reference/object)

모델을 바꿔 가며 시험할 때도 문서, 출력 형식, 근거 판정 기준은 그대로 둡니다. 결과표에는 형식 오류, 날짜 오류, 정보가 없는데 장소를 채운 경우, 근거 페이지 오류를 각각 나눠 셉니다. 응답 시간을 비교할 때는 모델 호출만 잰 것인지, 문서 파싱과 검색까지 포함한 것인지도 적습니다. 네 건을 모두 맞혔다면 이 네 예시를 통과했다는 뜻일 뿐입니다. 실제 운영에서 얼마나 정확할지 추정하려면, 실제로 들어오는 문서 유형과 그 빈도를 반영한 독립 표본이 더 필요합니다.

Shreyas Naphad는 [기계학습을 쉽게 풀어 쓴 입문 글](https://pub.towardsai.net/machine-learning-explained-like-youre-10-b1721023e37c)에서, 학습에 쓰지 않은 문제를 따로 남겨 두어야 모델이 답을 외웠는지 가려낼 수 있다고 설명합니다. 모델을 새로 학습시키지 않는 이 예시에서도 비슷한 착시가 생깁니다. 문서 D를 통과할 때까지 프롬프트를 고친 다음, 그 D를 최종 평가에 다시 넣는 경우입니다. 같은 양식에서 숫자만 바꾼 사본으로 평가해도 이 착시를 가려내기 어렵습니다. 최종 평가에는 다른 공연장이 만든 양식을 따로 남겨 두고, 정정란의 위치나 병합 셀의 방향이 달라져도 모델이 근거를 찾는지 확인합니다.

## 틀린 답을 수정할 곳 찾기

틀린 답이 나오면 모델을 바꾸기 전에, 어느 단계에서 정답을 잃었는지부터 찾습니다. 둘째 쪽이 검색 결과에 없었다면 문서를 나누는 방식이나 검색 경로부터 봅니다. 정정란까지 모델에 전달됐는데도 첫 쪽의 날짜를 골랐다면, ‘마지막 정정이 우선한다’는 우선순위 규칙이나 출력 판정 기준을 봅니다. 원본에 장소가 없다면 모델 변경보다 ‘미확정’을 표시하는 화면이 필요합니다. 로컬 모델을 고를 때도 속도와 메모리 외에 이 세 실패가 얼마나 자주 생기는지 따로 봅니다. AI가 생성한 문서나 이미지를 입력으로 받는다면, 내용을 추출하는 일과 그 자료의 출처·이용 조건을 확인하는 일도 별개의 작업입니다.

**검색 결과에는 정정란이 있는데 모델이 받은 입력에서는 잘렸다면 어떨까요?** Fareed Khan이 [문헌 사이의 관계를 지식 그래프로 묶어 질의한 실험](https://levelup.gitconnected.com/structuring-40-million-documents-into-an-agentic-knowledge-graph-92010e609dfa)에서는 관련 초록을 찾고도 그 뒷부분이 모델에 전달되지 않았습니다. 질문 1,000개와 검색 결과는 그대로 두고, 초록마다 모델에 넘기는 글자 수 한도만 1,100자에서 3,000자로 늘렸습니다. 그러자 정확도가 67.9%에서 82.4%로 올랐습니다. 문서 B도 검색 결과의 페이지 번호만 기록하면, 둘째 쪽 내용이 잘린 채 전달돼도 그 쪽을 ‘찾았다’고 셉니다. 모델에 실제로 건넨 텍스트에 ‘4월 4일로 변경합니다’까지 남았는지 보면, 검색은 성공했지만 모델 입력을 만드는 단계에서 정답을 잃은 경우를 가려낼 수 있습니다.

![왼쪽은 문서당 1,100~4,000자를 전달했을 때의 정답률, 오른쪽은 초록 길이 분포 위에 표시한 1,100자와 3,000자의 절단 위치](/img/development-notes/fareed-khan-abstract-truncation.png)

*Fareed Khan이 공개한 실험 저장소의 그림입니다. 왼쪽 그래프에서 같은 질문 1,000개의 정답률은 초록당 3,000자와 4,000자에서 모두 82.4%입니다. 오른쪽에서 1,100자를 나타내는 빨간 선은 초록 길이 분포의 봉우리보다 왼쪽에 있습니다. 3,000자는 이 표본에서 더 늘려도 정답률이 오르지 않은 지점일 뿐이므로, 공연 안내문에 맞는 길이는 공연 안내문으로 따로 재야 합니다. [저자의 실험 도표](https://github.com/FareedKhan-dev/agentic-knowledge-graph/blob/b825aa7eecaab6ee9025da473db63a7a48b73aa4/figures/truncation_effect.png) · [MIT 라이선스](/img/development-notes/fareed-khan-rag-MIT.txt)*

Khan은 글 말미에서 답의 출처를 찾아가는 경로와 답의 정확성을 다시 비교합니다. 그의 실험에서는 출처 경로가 확인됐다는 사실만으로, 이미 생성된 답이 맞는지 가려내지 못했습니다. 공연 안내에서도 ‘정정 공지를 인용했다’와 ‘그 공지가 지정한 날짜를 반환했다’는 따로 채점해야 합니다. 정리하면 문서를 읽는 AI가 맞혀야 할 것은 값 하나가 아닙니다. 정해진 형식으로, 올바른 근거 위치에서, 그 근거가 뜻하는 값을 꺼냈는지를 각각 확인해야 합니다.

## 함께 읽은 글

- **레코드와 근거 구조**  [JSONL을 쓰는 이유 · 미리보기](https://levelup.gitconnected.com/jsonl-the-format-we-didnt-know-we-needed-405e3ed407ab) · [복잡한 문서의 출력 형식 · 저자 공유 전문](https://aiadvances.org/how-to-accurately-extract-everything-from-documents-using-ai-cf12d0125238) · [문서 간 관계와 지식 그래프 · 저자 공유 전문](https://levelup.gitconnected.com/structuring-40-million-documents-into-an-agentic-knowledge-graph-92010e609dfa)
- **모델과 실행 환경**  [로컬 자료를 활용하는 에이전트 시스템 · 미리보기](https://medium.com/data-science-collective/a-step-by-step-guide-for-developing-your-personal-agentic-system-24c6cd6fa849) · [기계학습 입문 · 저자 공유 전문](https://pub.towardsai.net/machine-learning-explained-like-youre-10-b1721023e37c) · [Mac mini의 로컬 모델 비교 · 미리보기](https://medium.com/macoclock/i-tried-100-llms-on-m4-mac-mini-these-9-are-insane-772306e6eca3) · [macOS에서 로컬 모델 활용 · 미리보기](https://medium.com/macoclock/macos-27-has-a-hidden-llm-inside-10-amazing-things-you-can-do-with-it-44a28d8cc042)
- **구조화된 판단과 이미지**  [형식이 정해진 모델 출력과 의사결정](https://medium.com/@unicodeveloper/the-ultimate-guide-to-jev-the-new-frontier-ai-for-faster-decisions-acd78e5f4c56) · [이미지 변환 모델과 결과물의 이용 조건 · 미리보기](https://medium.com/@halfjourney/ai-is-already-making-images-of-things-that-never-happened-and-you-barely-notice-1a4f0cbe9bbe)
