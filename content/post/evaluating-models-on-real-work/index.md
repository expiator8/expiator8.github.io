---
slug: evaluating-models-on-real-work
title: "로컬 모델과 호스팅 모델을 같은 과제로 비교하기"
date: 2026-11-18
description: "작은 평가 세트로 품질, 처리 시간, 운영 비용을 각각 기록하는 읽기 노트입니다."
categories: ["Software"]
tags: ["개발 노트"]
---

도서관이 새 책 소개문을 받아 ‘과학·역사·예술’ 서가 중 하나로 분류한다고 해봅시다. 자신 없으면 사서에게 보내도 됩니다. 짧은 소개문에는 잘 맞는 로컬 모델과 긴 문장에서 안정적인 호스팅 모델이 후보라면, 모델이 붙인 분류표 몇 장만 보고 어느 쪽이 업무를 덜어 주는지 정하기는 어렵습니다.

## 모델보다 먼저 채점 규칙을 고정합니다

작은 평가 세트에 한 분야가 분명한 소개문, 두 분야가 겹치는 소개문, 표지 문구만 있어 판단하기 어려운 소개문을 섞습니다. 평가 전에 사서가 정답 또는 ‘자료 부족’을 정합니다. 출력은 세 분류 중 하나 또는 `검토`만 허용하고, 모델이 설명 문단을 붙이거나 정의하지 않은 분류를 만들면 형식 오류로 따로 기록합니다.

‘별의 밝기를 재는 망원경 제작 입문’은 과학으로, ‘보존된 그림 열 점으로 읽는 어느 왕조의 몰락’은 사서의 분류 기준에 따라 역사 또는 예술로 정할 수 있습니다. 두 번째 사례의 기준부터 사서끼리 합의하지 못하면 모델 간 점수 차이에 판정자의 차이까지 섞입니다. 한 번 모델을 비교한 뒤 그 결과에 맞춰 프롬프트를 고쳤다면, 개선 확인에는 아직 쓰지 않은 소개문이 필요합니다.

## 기권할 수 있는 분류기는 두 비율로 읽습니다

다음은 **정답이 정해진 소개문 10개**를 가정한 계산 예시입니다. 실제 모델의 측정값은 아닙니다.

| 후보 | 자동 분류 정답 | 자동 분류 오답 | 사서에게 보냄 | 자동 처리율 | 자동 처리분 정답률 |
|---|---:|---:|---:|---:|---:|
| A | 6 | 2 | 2 | 8/10 = 80% | 6/8 = 75% |
| B | 5 | 0 | 5 | 5/10 = 50% | 5/5 = 100% |

B의 100%는 다섯 건만 직접 분류해 얻은 수치입니다. 모두 기권하면 자동 처리율은 0%이고 자동 처리분 정답률은 분모가 없어 계산할 수 없습니다. 분야별로 범주를 혼동한 건수도 봅니다. 역사책을 예술로 보내는 오류가 반복되는 모델은 전체 점수가 같아도 해당 서가의 정리 부담을 키웁니다. [분류 지표와 혼동 행렬](https://scikit-learn.org/stable/modules/model_evaluation.html#confusion-matrix)

이제 기권 한 건을 사람이 처리하는 데 2분, 잘못 꽂힌 책을 찾아 고치는 데 8분이 걸린다고 **가정**합니다. A의 후속 작업은 `2×2 + 2×8 = 20분`, B는 `5×2 = 10분`입니다. 오류 수정 비용이 실제로 1분이라면 A는 6분, B는 여전히 10분으로 선택이 뒤집힙니다. 어떤 모델이 더 실용적인지는 틀린 답과 보류한 답에 얼마의 비용이 붙는지에 달려 있습니다.

![문서 10건에서 모델 A는 정답 6·오답 2·기권 2, B는 정답 5·오답 0·기권 5인 예시](/img/development-notes/model-coverage.webp)

*한 칸은 문서 하나입니다. B의 자동 처리분은 모두 맞았지만 나머지 다섯 건에는 사람이 필요합니다.*

## 로컬과 호스팅에 같은 업무를 줍니다

같은 소개문, 출력 형식, 종료 조건을 고정하고 모델 버전·양자화·입력 길이·재시도 횟수를 기록합니다. 응답이 길거나 호스팅 서비스가 일시적으로 응답하지 않은 요청도 분모에 남겨 둡니다. 사용자 대기 시간이 중요하다면 모델을 처음 불러오는 시간, 긴 입력을 읽는 시간, 답을 반환할 때까지 걸린 시간을 구분합니다.

비용은 예상 월 처리량으로 환산합니다. 로컬은 가동 장비와 유지 비용을, 호스팅은 입력·출력 사용량과 재시도를 포함합니다. 여기에 위 표의 사람 검토 시간까지 더하면, 저렴해 보인 후보가 실제로 덜 일하게 해 주는지 확인할 수 있습니다. 소량 표본의 100%는 후보를 다음 검증으로 넘길 단서입니다. 분류 오류가 남았을 때의 비용까지 소량 표본 하나로 확정할 수는 없습니다.

## 함께 읽은 글

- **비용과 실행 조건**  [로컬 하드웨어와 구독의 비용 비교 · 공개 미리보기](https://medium.com/@loengnavy/i-compared-a-2-499-mac-studio-to-a-200-month-ai-plan-the-math-surprised-me-dc6e9133e028) · [로컬 모델을 선택하는 여러 이유 · 공개 미리보기](https://medium.com/data-science-collective/is-running-a-local-llm-still-worth-it-after-haiku-5-5-0ab49c1f7fe2) · [Mac에서 로컬 모델의 실행 조건 · 공개 미리보기](https://medium.com/data-science-collective/what-is-the-best-local-llm-for-mac-in-2026-74997dc26341) · [조직의 코딩 도구 예산을 읽는 방법 · 공개 미리보기](https://levelup.gitconnected.com/microsoft-told-its-engineers-to-stop-using-ai-e670b40ec63d) · [에이전트 운영비를 어떻게 제한할까 · 공개 미리보기](https://ai.plainenglish.io/why-microsoft-and-uber-are-pulling-the-plug-on-ai-agents-1e1063469e08)
- **평가 과제의 범위**  [모델 출시 전망과 평가 환경 · 공개 미리보기](https://ai.plainenglish.io/openai-shocks-the-world-with-gpt-6-dc54b0db5d04) · [공개 모델의 단일 벤치마크 비교 · 공개 미리보기](https://medium.com/the-ai-studio/the-american-deepseek-is-here-and-it-just-beat-opus-5-on-a-viral-test-3588a89eb350) · [작은 모델의 퍼즐 결과 해석 · 공개 미리보기](https://medium.com/data-science-collective/did-stanford-just-kill-chatgpt-i-looked-heres-the-truth-55f2267c3903) · [동일한 개발 과제로 에이전트 비교하기 · 공개 미리보기](https://www.towardsdeeplearning.com/i-gave-fable-5-and-gpt-5-6-the-same-build-task-results-were-shocking-c39d7222991b) · [장시간 에이전트 작업에 관한 관점 · 공개 미리보기](https://ai.plainenglish.io/claude-fable-5-2-just-broke-every-rule-in-software-engineering-3af80d5ee0d6) · [AI에 대한 서로 다른 사용 경험 · 공개 미리보기](https://ai.plainenglish.io/most-people-think-ai-is-overhyped-they-have-no-idea-whats-coming-0b7f104f09d0) · [대화형 인터페이스에서 작업 실행으로 · 공개 미리보기](https://www.towardsdeeplearning.com/you-think-ai-is-overhyped-just-wait-until-you-see-what-comes-next-e581fc2e5a55)
- **학습 순서**  [직무에 맞는 AI 학습 범위 · 공개 미리보기](https://medium.com/illumination/learn-these-5-ai-skills-before-2027-a6437ec4d7b6) · [AI 애플리케이션 개발의 학습 순서 · 공개 미리보기](https://code.likeagirl.io/how-to-become-an-ai-engineer-in-2026-the-complete-learning-roadmap-d21e5748a0aa) · [에이전트 개발의 학습 순서 · 공개 미리보기](https://medium.com/data-science-collective/the-agentic-ai-engineer-roadmap-for-2026-skills-stack-and-order-fc1dfa17948d)
