---
slug: evaluating-models-on-real-work
title: "로컬 모델과 호스팅 모델을 같은 과제로 비교하기"
date: 2026-11-18
description: "작은 평가 세트로 품질, 처리 시간, 운영 비용을 각각 기록하는 읽기 노트입니다."
categories: ["Software"]
tags: ["개발 노트"]
---

도서관에서 새 책 소개문을 받아 ‘과학·역사·예술’ 서가 중 하나로 분류하는 일을 모델에 맡긴다고 해 봅시다. 모델은 자신이 없으면 답하지 않고 사서에게 넘겨도 됩니다. 후보는 짧은 소개문에 잘 맞는 로컬 모델과, 긴 문장에서도 안정적인 호스팅 모델(외부 업체가 서버에서 운영하며 API로 제공하는 모델)입니다. 모델이 붙인 분류 결과 몇 건만 보고는 어느 쪽이 사서의 일을 더 덜어 주는지 정하기 어렵습니다.

## 모델보다 먼저 채점 규칙을 고정합니다

모델을 돌리기 전에 평가 자료, 정답, 허용할 출력부터 정해 둡니다. 작은 평가 세트에는 세 종류의 소개문을 섞습니다. 한 분야가 분명한 소개문, 두 분야가 겹치는 소개문, 표지 문구만 있어 판단하기 어려운 소개문입니다. 평가 전에 사서가 소개문마다 정답 또는 ‘자료 부족’을 정합니다. 출력은 세 분류 중 하나 또는 `검토`만 허용합니다. 모델이 설명 문단을 덧붙이거나 정의하지 않은 분류를 만들면 형식 오류로 따로 기록합니다.

Anubhav가 [에이전트 개발의 학습 순서를 정리한 로드맵](https://medium.com/data-science-collective/the-agentic-ai-engineer-roadmap-for-2026-skills-stack-and-order-fc1dfa17948d)에서는 실패한 단계에서 다음 조사를 시작합니다. 이 분류기라면 두 가지 실패를 구분합니다. 요청이 시간 초과돼 응답을 받지 못한 건과, 응답은 받았지만 허용하지 않은 서가 이름이 들어온 건입니다. 첫 번째는 연결과 재시도를, 두 번째는 출력 검사와 프롬프트의 지침을 살펴볼 단서입니다.

‘별의 밝기를 재는 망원경 제작 입문’은 과학으로 분류하면 됩니다. 반면 ‘보존된 그림 열 점으로 읽는 어느 왕조의 몰락’은 사서의 분류 기준에 따라 역사도, 예술도 될 수 있습니다. 이런 사례는 사서끼리 기준부터 합의해야 합니다. 합의하지 못하면 모델 간 점수 차이에 채점한 사람 간 차이까지 섞입니다. 또 한 번 모델을 비교한 뒤 그 결과에 맞춰 프롬프트를 고쳤다면, 개선됐는지 확인할 때는 아직 평가에 쓰지 않은 소개문이 필요합니다.

AI를 업무에 익히는 실습으로, 한 주에 되풀이하는 일을 골라 첫 단계만 AI에 맡기고 틀린 점을 찾아 동료에게 설명해 보는 방법이 있습니다. 도서관에서는 소개문을 읽어 후보 서가를 정하는 일만 떼어 내면 됩니다. 사서는 오분류 한 건을 골라, 어떤 문장을 보고 판정을 바꿨는지 남깁니다. 그 문장을 회귀 검사(이미 알려진 오류가 다시 나타나는지 재현해 보는 검사) 자료에 넣으면 동료도 같은 이유로 판정을 재현할 수 있습니다.

## 기권할 수 있는 분류기는 두 비율로 읽습니다

모델이 답을 보류(기권)할 수 있으면 비율 두 개를 함께 봐야 합니다. 전체 중 몇 건을 직접 처리했는지(자동 처리율)와, 직접 처리한 것 중 몇 건을 맞혔는지(자동 처리분 정답률)입니다. 다음은 **정답이 정해진 소개문 10개**를 가정한 계산 예시입니다. 실제 모델의 측정값은 아닙니다.

| 후보 | 자동 분류 정답 | 자동 분류 오답 | 사서에게 보냄 | 자동 처리율 | 자동 처리분 정답률 |
|---|---:|---:|---:|---:|---:|
| A | 6 | 2 | 2 | 8/10 = 80% | 6/8 = 75% |
| B | 5 | 0 | 5 | 5/10 = 50% | 5/5 = 100% |

B의 100%는 다섯 건만 직접 분류해 얻은 수치입니다. 모두 기권하면 자동 처리율은 0%이고, 자동 처리분 정답률은 분모가 없어 계산할 수 없습니다. 어느 분야를 어느 분야로 혼동했는지도 셉니다. 역사책을 예술로 보내는 오류가 반복되는 모델은 전체 점수가 같아도 예술 서가를 정리하는 부담을 키웁니다. [분류 지표와 혼동 행렬](https://scikit-learn.org/stable/modules/model_evaluation.html#confusion-matrix)

이제 기권 한 건을 사람이 처리하는 데 2분, 잘못 꽂힌 책을 찾아 고치는 데 8분이 걸린다고 **가정**합니다. A의 후속 작업은 `2×2 + 2×8 = 20분`, B는 `5×2 = 10분`입니다. 오류 한 건을 고치는 데 실제로 1분이 걸린다면 A는 6분, B는 여전히 10분이어서 선택이 뒤집힙니다. 어떤 모델이 더 실용적인지는 틀린 답과 보류한 답에 각각 얼마의 비용이 붙는지에 달려 있습니다.

![붓꽃 세 종의 실제 종류와 예측을 교차한 혼동 행렬. 실제 versicolor 16개 중 10개는 맞고 6개는 virginica로 분류됐다.](/img/development-notes/scikit-learn-iris-confusion.png)

*scikit-learn 1.8의 공식 예제입니다. 세로는 실제 종, 가로는 예측한 종이고, 칸의 숫자는 붓꽃 표본 수입니다. 선형 SVM이 시험 표본 38개 중 틀린 6개는 모두 같은 칸에 모입니다. 이 실험에서는 모든 표본에 답했습니다. 도서 분류에서 기권을 허용한다면 ‘사서에게 보냄’ 열도 있어야 서가마다 남은 수작업이 보입니다. [공식 예제와 실행 조건](https://scikit-learn.org/1.8/auto_examples/model_selection/plot_confusion_matrix.html) · [BSD 3-Clause 라이선스](/img/development-notes/scikit-learn-BSD.txt)*

모델이 분류를 화면에 추천만 하다가 소장 목록에 직접 기록하게 되면, 오답 한 건의 비용도 달라집니다. 잘못된 추천은 읽고 넘기면 되지만, 잘못 저장된 결과는 찾아서 되돌려야 합니다. 자동 기록까지 시험할 때는 몇 건을 되돌렸는지, 사서 확인을 어느 시점에 넣었는지도 같은 표에 기록합니다.

![문서 10건에서 모델 A는 정답 6·오답 2·기권 2, B는 정답 5·오답 0·기권 5인 예시](/img/development-notes/model-coverage.webp)

*한 칸은 문서 하나입니다. B의 자동 처리분은 모두 맞았지만 나머지 다섯 건에는 사람이 필요합니다.*

## 로컬과 호스팅에 같은 업무를 줍니다

두 후보에는 같은 조건으로 같은 일을 시키고, 그 조건을 기록합니다. 소개문, 출력 형식, 종료 조건을 고정하고 모델 버전·양자화(quantization, 가중치를 낮은 정밀도로 줄여 저장하는 방식)·입력 길이·재시도 횟수를 적어 둡니다. 응답이 길거나 호스팅 서비스가 잠시 응답하지 않은 요청도 분모에 남겨 둡니다.

Sumit Pandey가 [같은 개발 과제로 두 코딩 에이전트를 비교한 글](https://www.towardsdeeplearning.com/i-gave-fable-5-and-gpt-5-6-the-same-build-task-results-were-shocking-c39d7222991b)에서 두 에이전트에 같은 제품을 주문하자, 한쪽은 명세에 로그인을 넣고 다른 쪽은 뺐습니다. 같은 목표를 줘도 각자 풀어낸 과제는 달라진 셈입니다. 분류기도 한 후보에만 사서의 예시 답안을 넣었다면 같은 과제로 비교한 것이 아닙니다. 두 모델 모두에 그 예시를 넣은 실행과 뺀 실행을 해 봅니다. 예시를 넣었을 때 두 후보가 모두 좋아진다면, 모델을 교체하지 않고도 얻을 수 있는 개선입니다.

Chandana는 [AI 애플리케이션 개발의 학습 순서를 정리한 로드맵](https://code.likeagirl.io/how-to-become-an-ai-engineer-in-2026-the-complete-learning-roadmap-d21e5748a0aa)에서 프롬프트나 모델을 바꿀 때마다 평가를 다시 돌리라고 권합니다. 사서에게 보여 줄 결과도 총점만으로 끝내지 않습니다. 같은 소개문 옆에 이전 판정과 새 판정을 나란히 붙입니다. 그러면 총점이 그대로여도, 예전에는 맞히던 과학책을 새 버전이 역사로 보내는 회귀를 바로 찾을 수 있습니다.

## 한 단어를 반환하는 데 드는 시간과 비용

출력이 서가 이름 한 단어뿐이어도, 긴 소개문을 읽는 시간과 비용은 따로 셉니다. 로컬 모델을 재 보면 첫 글자가 나오기까지는 오래 걸리고 그 뒤로는 빠를 수 있습니다. 이때는 초당 출력 토큰 수만으로 대기 시간을 설명할 수 없습니다. Anubhav가 [Mac에서 로컬 모델의 실행 조건을 비교한 글](https://medium.com/data-science-collective/what-is-the-best-local-llm-for-mac-in-2026-74997dc26341)처럼, 긴 입력을 읽는 구간과 답을 생성하는 구간을 나눠 잽니다. 모델 파일 크기, 실제로 쓸 수 있는 메모리, 실행기 버전도 함께 적어 둡니다. 서가 이름 한 단어만 돌려주는 업무에서는 긴 소개문을 처음 읽는 시간이 특히 잘 드러납니다. 코딩 과제에서 첫 출력까지의 시간과 양자화 방식을 함께 기록하는 예는 [로컬 코딩 모델의 성능을 작업으로 비교하기](/p/coding-model-evaluation/)에 있습니다.

비용은 한 달 예상 처리량으로 환산합니다. 로컬은 가동하는 장비와 유지 비용을, 호스팅은 입력·출력 사용량과 재시도를 포함합니다. 여기에 위 표에서 계산한 사람의 검토 시간까지 더해야, 저렴해 보이는 후보가 실제로 사람의 일을 줄여 주는지 확인할 수 있습니다. 작은 표본에서 나온 100%는 그 후보를 다음 검증으로 넘길 단서일 뿐입니다. 분류 오류가 남았을 때 드는 비용까지 작은 표본 하나로 확정할 수는 없습니다.

공개된 모델 효율 수치 가운데는 활성 가중치(토큰 하나를 만들 때 실제로 계산에 쓰이는 가중치)와 생성 토큰 수로만 추산해, 입력을 읽는 비용과 메모리 이동을 포함하지 않은 것도 있습니다. 긴 소개문 한 편을 읽고 ‘역사’ 한 단어를 내는 사례에서는 출력 토큰 수가 거의 같아도 처리 시간과 청구액이 달라집니다. 그래서 비용표에는 입력 길이도 열로 남깁니다.

Anubhav는 로컬 모델을 쓸지 따질 때 이미 가진 장비를 돌리는 경우와 새 장비를 사는 경우를 나누고, 외부로 보낼 수 없는 자료도 따로 봅니다. 도서관이 아직 공개되지 않은 소개문을 받는다면 이 구분이 중요합니다. 출판사가 외부 전송을 허용한 자료로만 두 모델을 비교하고, 나머지 자료로는 로컬 후보만 평가합니다. 비용도 이미 보유한 장비에 이번 분류 작업을 얹는 비용과, 이 일을 위해 새 장비를 사는 총비용을 구분해 적습니다.

결국 로컬 모델과 호스팅 모델 중 어느 쪽이 나은지는 모델 점수 하나로 정해지지 않습니다. 같은 평가 세트와 채점 규칙으로 정답률과 기권 비율을 재고, 오답과 기권에 드는 사람의 시간, 처리 시간과 비용, 자료를 외부로 보낼 수 있는지까지 함께 기록해야 판단할 수 있습니다.

## 함께 읽은 글

- **비용과 실행 조건**  [로컬 하드웨어와 구독의 비용 비교 · 공개 미리보기](https://medium.com/@loengnavy/i-compared-a-2-499-mac-studio-to-a-200-month-ai-plan-the-math-surprised-me-dc6e9133e028) · [로컬 모델을 선택하는 여러 이유 · 저자 공유 전문](https://medium.com/data-science-collective/is-running-a-local-llm-still-worth-it-after-haiku-5-5-0ab49c1f7fe2) · [Mac에서 로컬 모델의 실행 조건 · 저자 공유 전문](https://medium.com/data-science-collective/what-is-the-best-local-llm-for-mac-in-2026-74997dc26341) · [조직의 코딩 도구 예산을 읽는 방법 · 공개 미리보기](https://levelup.gitconnected.com/microsoft-told-its-engineers-to-stop-using-ai-e670b40ec63d) · [에이전트 운영비를 어떻게 제한할까 · 공개 미리보기](https://ai.plainenglish.io/why-microsoft-and-uber-are-pulling-the-plug-on-ai-agents-1e1063469e08)
- **평가 과제의 범위**  [모델 출시 전망과 평가 환경 · 공개 미리보기](https://ai.plainenglish.io/openai-shocks-the-world-with-gpt-6-dc54b0db5d04) · [공개 모델의 단일 벤치마크 비교 · 저자 공유 전문](https://medium.com/the-ai-studio/the-american-deepseek-is-here-and-it-just-beat-opus-5-on-a-viral-test-3588a89eb350) · [작은 모델의 퍼즐 결과 해석 · 공개 미리보기](https://medium.com/data-science-collective/did-stanford-just-kill-chatgpt-i-looked-heres-the-truth-55f2267c3903) · [동일한 개발 과제로 에이전트 비교하기 · 저자 공유 전문](https://www.towardsdeeplearning.com/i-gave-fable-5-and-gpt-5-6-the-same-build-task-results-were-shocking-c39d7222991b) · [장시간 에이전트 작업에 관한 관점 · 공개 미리보기](https://ai.plainenglish.io/claude-fable-5-2-just-broke-every-rule-in-software-engineering-3af80d5ee0d6) · [AI에 대한 서로 다른 사용 경험 · 공개 미리보기](https://ai.plainenglish.io/most-people-think-ai-is-overhyped-they-have-no-idea-whats-coming-0b7f104f09d0) · [대화형 인터페이스에서 작업 실행으로 · 저자 공유 전문](https://www.towardsdeeplearning.com/you-think-ai-is-overhyped-just-wait-until-you-see-what-comes-next-e581fc2e5a55)
- **학습 순서**  [직무에 맞는 AI 학습 범위 · 저자 공유 전문](https://medium.com/illumination/learn-these-5-ai-skills-before-2027-a6437ec4d7b6) · [AI 애플리케이션 개발의 학습 순서 · 저자 공유 전문](https://code.likeagirl.io/how-to-become-an-ai-engineer-in-2026-the-complete-learning-roadmap-d21e5748a0aa) · [에이전트 개발의 학습 순서 · 저자 공유 전문](https://medium.com/data-science-collective/the-agentic-ai-engineer-roadmap-for-2026-skills-stack-and-order-fc1dfa17948d)
