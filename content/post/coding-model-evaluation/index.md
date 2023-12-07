---
slug: coding-model-evaluation
title: "로컬 코딩 모델의 성능을 작업으로 비교하기"
date: 2026-08-26
description: "작은 모델 학습 예제와 코딩 도우미 사례에서 하드웨어, 실행기, 평가 과제를 구분합니다."
categories: [Software]
tags: [개발 노트]
---

코딩 모델 두 개가 모두 실행 가능한 프로그램을 만들었다. 다음 과제에서 하나는 오래된 글을 엉뚱한 새 페이지에 연결했다. 빌드가 통과한 사실만 점수판에 남기면 그 차이는 사라진다. 로컬 모델을 고를 때는 직접 맡길 일에서 틀린 답이 어떤 모양으로 나타나는지부터 정할 수 있다.

## 옛 주소 네 개로 만드는 채점표

작은 사이트에서 글 주소를 바꾼다고 하자. 이전 사이트와 새 사이트의 목록에는 경로, 언어, 같은 글임을 식별하는 문서 번호가 있다. 모델이 만들어야 할 결과는 예전 경로와 새 경로가 한 쌍씩 들어 있는 CSV다. 다음은 평가자가 따로 보관할 정답의 예다.

| 문서 | 이전 경로 | 기대 도착지 |
| --- | --- | --- |
| 21 한국어 | `/old/ko/start` | `/ko/guide/start` |
| 21 영어 | `/old/en/start` | `/en/guide/start` |
| 38 한국어 | `/old/ko/drawing` | `/ko/studio/line` |
| 40 한국어 | `/old/ko/line` | `/ko/guide/queue` |

파일명만 비교하면 두 번째 언어를 놓치거나 ‘line’이 들어간 다른 글로 보낼 수 있다. 한 예전 주소의 행이 딱 하나이며, 그 행의 도착지가 기대한 주소여야 1점이다. 앞의 두 행이 맞고 세 번째가 누락되고 네 번째가 두 번 나오면 2/4점이다. 네 번째 행 하나가 정답이어도 독자는 어느 규칙이 먼저 적용될지 모른다. 어느 원본에도 없는 추가 행도 별도로 집계한다. 행을 많이 출력하는 것으로 누락을 가릴 수 없게 하는 셈이다.

같은 입력으로 두 모델을 각각 새 작업 폴더에서 시작한다. 모델에게는 정답 파일을 주지 않고 두 목록과 매핑 형식만 준다. 평가자가 결과를 읽어 누락·중복·잘못된 목적지를 기록한다. 새 사이트의 모든 페이지가 HTTP 200을 돌려줘도 채점은 필요하다. 영어 글 대신 한국어 글이 뜨는 오류는 상태 코드로 찾을 수 없다.

## 도구 제작은 다른 과제로 잰다

이번에는 매핑 파일에서 중복 원본을 찾아 종료 상태로 알리는 작은 Go 도구를 맡긴다. 정상 네 행을 주면 종료 코드 0, 네 번째 행을 하나 더 붙이면 0 이외의 값과 중복 주소가 나와야 한다. 모델이 직접 쓴 테스트와 별도로 평가자가 이 두 입력을 실행한다. 이렇게 해야 결과를 잘 만드는 모델과 결과를 확인하는 도구를 잘 만드는 모델을 각각 고를 수 있다. 실제로 Go 명령줄 도구와 사이트 이전을 함께 실험한 저자의 공개 기록에서도 두 과제의 순위가 달랐다. [Rost Glukhov의 실험 조건과 결과](https://www.glukhov.org/ai-devtools/opencode/llms-comparison/) · [Go testing 문서](https://pkg.go.dev/testing)

속도는 같은 장치에서 가중치를 처음 읽는 시간, 첫 출력까지의 시간, 마지막 검사가 끝날 때까지의 시간으로 나눠 적는다. 가중치를 이미 올린 재실행과 첫 실행을 섞으면 메모리에 올리는 비용이 모델의 추론 속도로 보인다. 양자화 방식, 컨텍스트 길이, 실행기 버전, 도구 허용 범위를 함께 남기고 같은 과제를 여러 번 시킨다. 네 행으로는 한글·영문 혼동이나 중복 처리의 약점을 발견할 수 있다. 실제 이전을 맡길 수준인지 판단하려면 언어와 예외 규칙이 다른 새 표본에서도 같은 기준을 적용해야 한다.

Python으로 만든 작은 문자 모델도 이전 문자들을 보고 다음 문자의 확률을 구한 뒤, 뽑은 문자를 다시 입력에 붙여 이름을 완성한다. 그럴듯한 글자열을 만드는 과정에는 그 이름이 목록에 실제로 있는지 조회하는 단계가 없다. 주소 이전 과제에서 유창한 설명과 도착지의 실재를 따로 채점한 이유다. 또 한 모델에 Python 스크립트를, 다른 모델에 Go 실행 파일을 만들라고 하면 의존성 준비나 컴파일 시간이 뒤섞인다. 업무에 어느 언어가 어울리는지를 고르는 실험과, 같은 언어에서 두 모델이 얼마나 정확한지를 재는 실험은 각각 결과를 기록한다.

채점용 도구 자체가 느려도 모델이 느린 것으로 오인할 수 있다. Python으로 만든 비교 도구라면 새 프로세스에서 도움말만 띄울 때와 첫 파일을 실제로 읽을 때의 시간을 나누어 본다. 무거운 모듈의 임포트를 첫 사용까지 미루면 도움말은 빨라져도 첫 변환에서는 그 시간을 지불한다. 둘 중 하나만 기록하면 기동 비용이 사라진 것처럼 보인다.

## 더 읽기

- 로컬 비교 실험 [OpenCode에서 모델을 비교한 실험](https://pub.towardsai.net/best-llms-for-opencode-tested-locally-6f10ae80f733)은 실행기와 양자화 조건을 명시한다. [로컬 LLM과 코딩 도우미 · 공개 부분](https://agentnativedev.medium.com/local-llms-that-can-replace-claude-code-6f5b6cac93bf)은 장치에서 운영하는 비용을, [로컬 AI 작업 공간 사례](https://www.towardsdeeplearning.com/pewdiepie-released-his-trillion-dollar-ai-project-for-free-442573dedd43)는 데이터와 작업이 어디에서 실행되는지를 묻는다. 문자 모델이 다음 글자를 고르는 과정은 [작은 파이썬 GPT 구현 읽기 · 저자 공유 전문](https://www.towardsdeeplearning.com/andrej-karpathy-just-built-an-entire-gpt-in-243-lines-of-python-7d66cfdfa301)에서 따라갈 수 있다.
- 컴파일 피드백을 논한 [코드 생성 도구와 언어 선택](https://medium.com/@NMitchem/if-ai-writes-your-code-why-use-python-bf8c4ba1a055), 언어 생태계의 차이를 다룬 [프로그래밍 언어 선택 기준 · 전문 확인](https://blog.stackademic.com/the-best-programming-language-for-2026-according-to-reality-not-twitter-df2a690a984d), 시작 시 임포트 비용에 주목한 [Python 3.15를 살펴본 글 · 저자 공유 전문](https://medium.com/pythonic-af/i-didnt-expect-python-3-15-to-change-this-much-bd4909d15e88)은 실행 환경을 고정해야 할 이유와 연결된다.
- [에이전트 입력 토큰 비용](https://medium.com/data-science-collective/agentic-ai-how-to-save-on-tokens-9a1571ac6c85)은 캐시와 입력 토큰을 분리해 살피는 자료다. [데이터 처리 라이브러리 Polars · 공개 부분](https://medium.com/the-pythonworld/9-modern-python-libraries-you-must-know-in-2026-e8a60611646b)의 Polars 예시는 데이터 변환 과제를 만들 때 같은 입력과 연산을 고정하는 출발점이 된다.
