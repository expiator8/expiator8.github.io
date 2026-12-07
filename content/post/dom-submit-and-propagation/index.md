---
slug: dom-submit-and-propagation
title: "버튼을 눌렀는데 폼도 제출되는 이유"
date: 2026-07-22
description: "폼 안의 버튼으로 기본 동작, 이벤트 전파, 비동기 처리의 차이를 확인합니다."
categories: ["Software"]
tags: ["JavaScript", "DOM"]
---

설문 폼에 ‘도움말’ 버튼을 추가했더니 도움말과 함께 설문이 제출됐습니다. 버튼의 클릭이 부모 폼으로 전파된 탓이라고 생각해서 `stopPropagation()`을 넣어도 여전히 제출됩니다. 한 번의 클릭에서 이벤트가 이동하는 일과 브라우저가 수행하는 동작이 각각 일어나기 때문입니다.

## 버튼의 역할부터 정합니다

```html
<form id="survey">
  <label>관심 주제 <input name="topic" required></label>
  <button type="button" id="help">도움말</button>
  <button type="submit">응답 보내기</button>
</form>
```

일반적인 폼 안에서 `type`을 생략한 버튼은 제출 버튼으로 동작할 수 있습니다. 도움말 버튼에 `type="button"`을 주면 클릭을 관찰하는 상위 요소도 그대로 쓸 수 있고 폼 제출은 일어나지 않습니다. 자바스크립트로 제출을 처리할 때는 제출 버튼의 `click`보다 폼의 `submit`을 받는 편이 정확합니다. 그러면 텍스트 입력 중 Enter 키로 제출하는 경로도 함께 처리합니다. [HTML 버튼 명세](https://html.spec.whatwg.org/multipage/form-elements.html#the-button-element)

## 두 메서드는 다른 질문에 답합니다

| 원하는 동작 | 사용할 방법 |
|---|---|
| 제출 시 브라우저의 페이지 이동을 취소하고 현재 화면에 결과를 표시합니다. | 폼의 `submit` 리스너에서 `event.preventDefault()`를 호출합니다. |
| 자식 요소 클릭을 이미 처리했고 버블링 단계에서 부모의 클릭 리스너가 작동하면 안 됩니다. | 자식 리스너에서 `event.stopPropagation()`을 호출합니다. |
| 부모가 어느 버튼에서 클릭이 시작됐는지 알고 싶습니다. | 전파를 유지하고 부모 리스너에서 `event.target`으로 최초 대상을 확인합니다. |

`preventDefault()`는 취소할 수 있는 이벤트에만 효과가 있고, `passive` 리스너에서는 기본 동작을 막을 수 없습니다. `stopPropagation()`은 같은 요소의 다른 리스너 실행까지 막지는 않습니다. 또 자식이 처리할 때에는 이미 부모의 캡처 단계 리스너가 실행됐을 수 있습니다. [DOM 이벤트 명세](https://dom.spec.whatwg.org/#interface-event)

![같은 설문에서 도움말을 눌렀을 때 왼쪽 폼은 submit을, 오른쪽 폼은 버블링된 click을 기록한 화면](/img/development-notes/survey-native-submit.png)

*두 폼에 같은 주제를 입력하고 도움말을 한 번씩 눌러 직접 재현했습니다. 왼쪽은 클릭 전파를 끊었어도 폼의 제출 이벤트가 발생했습니다. 오른쪽은 일반 버튼이어서 폼까지 클릭만 전달됐습니다. 기록을 남기기 위해 양쪽 모두 제출 리스너에서 페이지 이동을 취소했습니다. [MDN의 폼 제출 이벤트](https://developer.mozilla.org/en-US/docs/Web/API/HTMLFormElement/submit_event)*

비동기 제출에서는 취소 시점도 중요합니다. 폼 리스너의 첫 부분에서 `event.preventDefault()`를 호출한 뒤 서버 응답을 기다립니다. 첫 `await`를 지나서 취소하려 하면 브라우저가 이미 기본 동작을 실행할 수 있습니다. 확인할 때는 도움말 클릭, 제출 버튼 클릭, 입력칸에서 Enter의 세 경로를 따로 시도합니다. 세 경로를 나누면 ‘버튼 종류가 잘못됐다’와 ‘폼 리스너가 기본 동작을 취소하지 않았다’를 바로 구분할 수 있습니다.
