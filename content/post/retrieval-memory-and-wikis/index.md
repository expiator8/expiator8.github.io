---
slug: retrieval-memory-and-wikis
title: "검색할 자료와 미리 정리할 지식을 고르는 기준"
date: 2026-08-26
description: "RAG와 개인 위키를 자료 갱신 빈도, 질문 반복 횟수, 답변 검증 비용으로 비교합니다."
categories: [Software]
tags: [개발 노트]
---

수강생이 “오늘 신청한 온라인 수업은 몇 시간 전까지 취소할 수 있나요?”라고 물었습니다. 검색 결과에는 48시간과 24시간이 모두 나옵니다. 두 숫자를 나란히 인용해 답해도 수강생은 언제까지 취소해야 하는지 정할 수 없습니다. 그래서 두 가지를 따로 살펴야 합니다. 검색이 맞는 자료를 가져왔는지, 그리고 답변이 그 자료를 이 수강생의 경우에 맞게 적용했는지입니다.

## 문서 세 개로 먼저 틀려 보기

표현은 비슷하지만 적용 대상이 다른 문서 몇 개로 먼저 시험하면, 검색과 답변이 어디서 틀리는지 볼 수 있습니다. 아래 규정은 실험용 가상 자료입니다. A는 4월 말까지의 온라인 신청에 적용한 옛 공지로, 기한이 48시간입니다. B는 5월 1일 이후 신청분부터 적용하도록 개정한 온라인 공지로, 기한이 24시간입니다. C는 개정일과 무관하게 현장 수업에 적용하는 별도 규정입니다. 세 문서 모두 ‘수업 취소’라는 표현을 쓰므로, 질문과 비슷한 문장을 찾는 것만으로는 정답 문서가 정해지지 않습니다.

|질문에 주어진 조건|기대하는 근거|답변에서 볼 것|
|---|---|---|
|5월 2일 신청한 온라인 수업|B|수업 시작 24시간 전이라는 기한과 적용일|
|4월 15일 신청한 온라인 수업|A|이전 규정의 48시간과 신청일 기준|
|신청일도 수업 형태도 모름|A·B·C의 적용 범위|기한을 단정하지 않고 필요한 조건을 질문|

검색 후보가 A와 C뿐이면, 답변 모델에게 문체를 아무리 다시 가르쳐도 첫 질문의 답인 24시간을 근거 있게 알아낼 수 없습니다. 이때 고칠 곳은 검색입니다. 후보에 B가 있었는데도 A를 인용했다면 그다음 단계, 즉 답변을 만드는 단계의 문제입니다. 모델이 수업 형태, 시행일, 질문 속 신청일을 맞춰 읽는지 점검합니다.

![이전 규정 A와 현장 수업 규정 C를 제외하고 현행 온라인 규정 B를 선택하는 예시](/img/development-notes/retrieval-scope.webp)

*세 문서 모두 ‘취소’를 언급합니다. 날짜와 수업 형태까지 맞는 문서를 찾아야 24시간이라는 답을 쓸 수 있습니다.*

## 검색할 때마다 찾을까, 미리 표를 만들까

질문할 때마다 관련 원문을 검색해 답변에 활용하는 방식을 RAG(retrieval-augmented generation, 검색 증강 생성)라고 합니다. 이 방식과 자주 묻는 내용을 위키에 미리 정리해 두는 방식 중 어느 쪽이 나은지는, 같은 질문이 얼마나 반복되는지와 자료가 얼마나 자주 바뀌는지에 달려 있습니다. 공지 세 개에 대해 한 번만 묻는다면 원문을 바로 찾아 적용 대상을 대조하는 편이 빠릅니다. 같은 문의가 매주 들어오면 위키에 표를 만들어 둘 수 있습니다. 표에는 수업 형태, 적용 시작일, 적용 종료일, 무엇을 기준일로 삼는지, 원문 위치를 적습니다. 재질문 때 같은 비교를 반복하지 않아도 되는 대신, 새 공지가 들어오면 표도 갱신해야 합니다. 원문에 따라 답이 달라질 수 있는 항목에는 마지막으로 확인한 판본을 남깁니다. 위키의 주장마다 원문 위치와 판본을 붙여 두는 방법은 [LLM 위키에 원문과 해석을 함께 남기는 방법](/p/llm-wiki-authoring-sources/)에서 자세히 다뤘습니다.

위키 표를 만들었다면 일부러 B를 다음 판본으로 교체해 봅니다. 원문은 바뀌었는데 표는 그대로인 상태에서 시스템을 관찰합니다. 낡은 답을 그대로 확신하는지, 아니면 새 판본을 발견해 답변을 멈추거나 원문으로 다시 확인하는지 봅니다. 자료가 자주 바뀌는 주제에는 이 갱신 비용이 중요합니다.

개정 공지가 나올 때 운영자에게 먼저 알려야 한다면 일이 하나 더 생깁니다. 수강생의 질문을 받아 B를 찾는 검색이나, A와 B의 적용일을 정리해 둔 위키만으로는 누구에게도 알림이 가지 않습니다. 이때는 새 판본을 감지하는 자동 작업을 두고, 그 작업이 달라진 조건을 찾아 운영자용 검토 항목을 만들게 할 수 있습니다. 이 작업은 같은 판본에 두 번 실행해도 검토 항목을 한 건만 만들어야 합니다(멱등성, idempotency). 검색의 결과는 근거 문서, 위키의 결과는 비교표, 자동 작업의 결과는 확인할 항목이라고 정해 두면, 어느 단계에서 중복이 생겼는지 찾기 쉽습니다.

## 근거를 찾은 비율과 답변의 정확도를 나눠 재기

평가할 때는 검색이 정답 문서를 찾아왔는지와 최종 답이 맞았는지를 따로 셉니다. 규정을 아는 사람이 질문 10개와 각 질문의 정답 문서, 기대 행동을 먼저 정한다고 합시다. 검색 상위 세 후보 안에 정답 문서가 한 개라도 들어온 질문이 8개라면, 이 실험의 **상위 3개 적중률**은 8/10입니다. 그 8개 중 최종 답도 맞은 질문이 6개라면, 나머지 2개는 검색이 근거를 가져왔는데도 답변이 적용을 잘못한 경우입니다. 실제 측정치가 아니라 평가표를 읽는 예입니다. 답을 보류해야 하는 질문은 따로 세어, 무조건 대답하는 시스템이 높은 점수를 얻지 않도록 합니다.

Fareed Khan이 [대규모 RAG 파이프라인과 근거 표시를 다룬 글](https://levelup.gitconnected.com/building-a-rag-pipeline-for-10m-documents-with-near-zero-hallucination-788e4b5b7f25)에서 공개한 구현도 중복 제거, 검색 후보 결합, 재정렬(reranking), 근거 확인을 단계별로 나눕니다. 작은 규정집으로 시작해도 어느 단계가 실패했는지 나눠 기록하는 원리는 같습니다. [Fareed Khan의 RAG 예제 코드](https://github.com/FareedKhan-dev/rag-zero-hallucinations)

Fareed Khan은 근거가 있는 질문과 없는 질문을 각각 100개씩 준비했습니다. 아래 그림의 오른쪽 열은 시스템이 답변을 보류한 횟수입니다. 그 열의 아래 칸 98건은 근거 없는 답을 피한 경우이고, 위 칸 54건은 문서에 근거가 있는데도 답을 내놓지 못한 경우입니다. 취소 안내를 운영한다면 두 횟수를 함께 봐야 합니다. 잘못된 기한을 알려 준 횟수와, 규정이 있는데도 상담원에게 돌린 횟수입니다.

![Fareed Khan의 평가 결과. 답할 수 있는 질문은 46건에 답하고 54건을 보류했고, 답할 수 없는 질문에도 2건은 답하고 98건을 보류했다.](/img/development-notes/fareed-khan-rag-confusion.png)

*근거 없는 답변은 왼쪽 아래의 2건입니다. 이 비율을 구할 때 분모는 답할 수 없는 질문 100건입니다. [Fareed Khan의 원본 그림](https://github.com/FareedKhan-dev/rag-zero-hallucinations/blob/31a0d57960472363f7342b7190871e1f76374534/figures/confusion_2x2.png) · [MIT 라이선스와 저작권 고지](/img/development-notes/fareed-khan-rag-MIT.txt)*

### 문서가 많아지면 무엇이 느려질까

문서가 늘 때 느려지는 지점과 답의 정확도는 따로 재야 합니다. 같은 연구에서 1,000만 개까지 늘린 것은 실제 문서가 아니라 합성 벡터입니다. 그 규모에서 벡터 인덱스를 조회한 시간의 95백분위수(p95, 조회 100건 중 95건이 이 시간 안에 끝났다는 뜻)는 18.48밀리초였습니다. 이 값은 인덱스 조회 시간일 뿐입니다. 수강생이 질문을 보낸 뒤 답변 문장을 생성하고 근거까지 확인하는 데 걸리는 시간은 별도로 재야 합니다. 공지가 늘어도 기한을 정확히 안내하는지 알아보려면, 앞의 평가표를 실제 공지와 질문으로 다시 채워야 합니다.

![합성 벡터 수에 따른 검색 지연의 95백분위수, 디스크 사용량, 인덱스 구축 시간. 세 그래프 모두 천만 개까지 실측한 파란 점과 1억 개를 추정한 빨간 점을 구분한다.](/img/development-notes/fareed-khan-rag-scale.png)

*파란 점은 10만·100만·1,000만 벡터의 실측값입니다. 빨간 점은 세 실측값을 바탕으로 1억 벡터에서의 값을 외삽한 결과입니다. [Fareed Khan의 원본 그래프](https://github.com/FareedKhan-dev/rag-zero-hallucinations/blob/31a0d57960472363f7342b7190871e1f76374534/figures/scale_lab.png) · [MIT 라이선스와 저작권 고지](/img/development-notes/fareed-khan-rag-MIT.txt)*

정리하면 기준은 같은 질문이 얼마나 반복되는지와 자료가 얼마나 자주 바뀌는지입니다. 한 번 묻고 마는 질문은 그때그때 원문을 검색해 답하는 편이 빠릅니다. 같은 질문이 반복되면 위키에 비교표를 만들어 두되, 원문이 바뀔 때마다 표를 갱신하는 비용도 함께 셉니다. 어느 쪽을 고르든 검색이 근거를 찾았는지와 답변이 그 근거를 올바르게 적용했는지를 나눠 재야 어디를 고칠지 알 수 있습니다.

## 더 읽기

RAG와 축적형 위키가 어울리는 질문의 차이는 [RAG와 위키에 어울리는 작업](https://pub.towardsai.net/andrej-karpathy-killed-rag-or-did-he-the-llm-wiki-pattern-7824d876e790), [반복되는 문서 질의](https://ai.plainenglish.io/rag-is-dead-karpathys-llm-wiki-is-the-future-project-explained-2ae6541616cb), [관리 부담을 고려한 개인 위키](https://evoailabs.medium.com/why-andrej-karpathys-llm-wiki-is-the-future-of-personal-knowledge-7ac398383772), 구현 단계는 [대규모 RAG와 근거 표시 · 저자 공유 전문](https://levelup.gitconnected.com/building-a-rag-pipeline-for-10m-documents-with-near-zero-hallucination-788e4b5b7f25)에서 비교할 수 있습니다.

실행 가능한 절차와 메모리의 관계는 [검색·위키·실행 가능한 지식 · 저자 공유 전문](https://ai.gopubby.com/rag-llm-wiki-or-gbrain-how-your-agent-remembers-changes-everything-56829e66725c), [MemPalace의 세션 간 기억 · 공개 부분](https://medium.com/@creativeaininja/mempalace-the-viral-ai-memory-system-that-got-22k-stars-in-48-hours-an-honest-look-and-setup-26c234b0a27b), 여러 위키 도구와 사용 경험은 [여러 LLM 위키 구현 비교](https://blog.stackademic.com/rag-is-dead-llm-wiki-andrej-karpathys-idea-is-what-comes-next-a71fa3c414a4), [연구 노트 위키 사용기](https://pub.towardsai.net/i-used-karpathys-llm-wiki-to-build-a-research-brain-that-updates-itself-ff02dda47335), [연구 자료를 누적하는 마크다운 위키](https://medium.com/neuralnotions/andrej-karpathy-stopped-using-ai-to-write-code-hes-using-it-to-build-a-second-brain-instead-cddceadc5df5)에서 이어집니다.
