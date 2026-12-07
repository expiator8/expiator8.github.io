---
slug: software-review-and-evidence
title: "코드 리뷰에서 어떤 증거를 요구할까"
date: 2026-12-04
description: "AI가 만든 변경과 사람이 만든 변경 모두에 적용할 수 있는 리뷰 질문을 재현성, 책임, 이력으로 정리합니다."
categories: ["Software"]
tags: ["개발 노트"]
---

센서 메시지를 일괄 저장해 처리량을 높였다는 변경을 리뷰한다고 해봅시다. 입력 1,000개가 1,000행이 되는 정상 테스트는 통과합니다. 여기서 리뷰어가 한 번 더 물어볼 만한 질문이 있습니다. **DB 저장은 성공했는데 수신 확인이 브로커까지 도달하지 않으면 어떻게 될까요?**

## 메시지 하나가 두 번 도착하는 순서

센서가 측정할 때마다 고유한 `reading_id`를 발급하고, 네트워크 오류로 같은 측정이 재전송될 때는 그 ID를 유지한다고 가정합니다. 워커가 수동으로 수신 확인(ack)을 보내는 큐에서는 다음 순서가 가능합니다. [RabbitMQ의 메시지 재전달](https://www.rabbitmq.com/docs/reliability)

| 순서 | 워커가 한 일 | 브로커와 DB의 상태 |
|---|---|---|
| 1 | 측정 A를 받아 DB에 커밋 | DB에 A가 있고 브로커는 확인 대기 |
| 2 | 수신 확인 전 연결 종료 | 브로커가 A를 재전달할 수 있음 |
| 3 | 새 워커가 A를 다시 받음 | 재처리 방식을 결정해야 함 |

확인을 먼저 보내면 반대 상황이 생깁니다. 브로커는 전달이 끝났다고 보는데 DB 쓰기가 실패해 측정이 사라질 수 있습니다. 이 서비스에서 원하는 결과는 ‘전달 시도 횟수’와 무관하게 물리적 측정 하나가 한 행으로 남는 것입니다.

![측정 저장 후 수신 확인이 유실되고 같은 메시지가 다시 전달되는 순서](/img/development-notes/missing-ack.webp)

*브로커는 첫 저장의 성공을 알 수 없습니다. 재전달 후 데이터베이스에 측정 한 행만 남는지 확인합니다.*

## 검증할 조건을 저장소에 표현합니다

`reading_id`를 기본 키로 가진 SQLite 테이블이라면 중복된 키를 무시하는 INSERT를 쓸 수 있습니다. 아래는 SQL 바인딩에 `("A", 214)`를 두 번, `("B", 214)`를 한 번 건넨다는 예입니다. 214는 섭씨 온도를 0.1도 단위 정수로 표현한 값입니다.

```sql
INSERT INTO readings (reading_id, temperature_tenths)
VALUES (?, ?)
ON CONFLICT (reading_id) DO NOTHING;
```

기대 결과는 `A=214, B=214` 두 행입니다. 서로 다른 측정이 같은 온도일 수 있으므로 값으로 중복을 가려서는 안 됩니다. 같은 A를 서로 다른 워커가 동시에 받더라도 기본 키가 둘째 INSERT를 가려 줍니다. 수신 확인은 커밋이 성공한 다음에 보냅니다. 배치 단위 확인이라면 확인 대상 메시지 전체가 커밋된 범위에 속하는지도 확인합니다. [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html) · [RabbitMQ 수신 확인](https://www.rabbitmq.com/docs/confirms)

전제도 리뷰 대상입니다. 발신 장비가 재전송할 때마다 새 ID를 만들면 위 제약은 두 요청을 구별하지 못합니다. 반대로 같은 ID에 다른 온도가 실릴 수 있다면 `DO NOTHING`은 충돌을 정상 중복으로 숨깁니다. 그 차이를 찾아야 하는 시스템이라면 최초 저장값과 재전달값을 대조하고 불일치를 기록해야 합니다.

## 리뷰에 남길 증거

재현에서는 A의 커밋 직후, 수신 확인 직전에 워커를 중단합니다. 재시작 뒤 A와 B의 키 집합, 각 값, 큐에 남은 미확인 건수를 봅니다. 또 커밋 전의 쓰기 실패가 확인으로 처리되지 않는지도 봅니다. 최종 행 수만 세면 A 하나가 빠지고 B 하나가 중복된 오류를 놓칠 수 있습니다. 배치 크기를 바꿔 처리량을 비교할 때에도 이 조건들을 먼저 동일하게 적용해야 합니다.

실패한 검사 이름도 증거가 됩니다. Vinod Pal의 테스트 이름 원칙을 적용하면 ‘배치 저장 테스트’보다 ‘커밋 실패 후에는 수신 확인을 보내지 않는다’가 낫습니다. 워커가 저장 예외를 삼키고 다음 줄에서 확인을 보낼 때 어느 약속이 깨졌는지 바로 읽힙니다.

이 사례의 리뷰 코멘트는 짧아질 수 있습니다. “커밋 뒤 연결을 끊고 재전달한 A와 새 측정 B가 각각 한 번 남는지 보여 주세요.” 실패 순서와 기대 상태를 함께 적으면 작성자는 무엇을 보완할지 알고, 다음 리뷰어는 이미 무엇을 확인했는지 알 수 있습니다.

Vinod Pal의 리뷰 사례에서는 승인자가 둘이어도 각자 상대가 재시도를 확인했다고 생각합니다. 이 변경에 두 사람이 참여한다면 한 사람은 같은 ID가 두 번 들어올 때 남는 DB 행을, 다른 한 사람은 워커를 어느 지점에서 죽였고 브로커가 무엇을 재전달했는지 확인할 수 있습니다. 최종 승인에는 양쪽에서 관찰한 결과를 같이 남깁니다.

CodeTune은 코드 줄 수보다 다음 변경에서 어떤 조건이 함께 바뀌는지를 묻습니다. 이 워커에서 저장과 수신 확인을 공통 함수 하나로 묶는 제안이 들어왔을 때도 같은 질문이 통합니다. DB에는 이미 A가 있지만 브로커에는 확인이 안 간 순간을 테스트가 계속 만들 수 있는지 봅니다. 함수가 짧아져도 그 지점을 재현할 수 없다면, 리뷰어가 꼭 확인해야 할 실패 하나가 가려집니다.

## 함께 읽은 글

- **검사의 범위**  [빠르지만 메시지를 잃은 재작성 · 공개 미리보기](https://levelup.gitconnected.com/i-barely-read-my-ais-code-anymore-here-s-what-i-check-instead-d0ca8e4573af) · [데이터베이스 호환성 테스트의 빈틈 · 공개 미리보기](https://canartuc.medium.com/40-years-built-this-database-ai-copied-it-46-000-tests-passed-one-query-broke-it-7c8e308f5d84) · [빠르게 만든 MVP의 데이터 처리 · 공개 미리보기](https://levelup.gitconnected.com/the-vibe-coding-trap-why-ai-generated-mvps-are-quietly-bankrupting-early-stage-startups-f6d06065348e) · [개발 수명 주기에 검증을 넣는 방법 · 공개 미리보기](https://medium.com/data-science-collective/googles-new-sdlc-guide-draws-a-hard-line-between-vibe-coding-and-agentic-engineering-29ee5514c48c) · [생성 속도와 검토 속도의 차이 · 공개 미리보기](https://medium.com/@lordmoma/stop-reading-the-code-94ec2d9c7bfa) · [컴파일러가 확인할 수 있는 성질 · 공개 미리보기](https://aiadvances.org/this-changes-everything-you-thought-about-ai-coding-03f9f295eef3) · [유지보수자가 코드 품질을 판단하는 맥락 · 공개 미리보기](https://levelup.gitconnected.com/linus-torvalds-said-the-quiet-part-out-loud-about-ai-and-code-quality-934b2d4be398)
- **코드와 리뷰 책임**  [클린 코드 원칙이 맞지 않는 순간 · 저자 공유 전문](https://medium.com/codeelevation/7-clean-code-truths-that-look-wrong-until-you-gain-experience-c0b3734c6ded) · [클린 코드의 가독성 원칙 · 공개 미리보기](https://medium.com/skillstuff/10-clean-code-rules-i-never-break-d71351868a6e) · [승인자가 둘인데 버그가 통과한 이유 · 저자 공유 전문](https://medium.com/javarevisited/10-popular-code-review-practices-that-are-actually-toxic-fc5ad8f0f8c6) · [변수 이름에 남겨야 할 정보 · 저자 공유 전문](https://medium.com/javarevisited/10-proven-clean-code-truths-i-know-that-are-best-as-a-senior-developer-14e753309f15) · [리뷰 코멘트에서 배운 구현 패턴 · 공개 미리보기](https://medium.com/futura-creative/5-coding-patterns-i-quietly-stole-from-senior-developers-757c9586c17d) · [Git 이력을 나중의 조사에 쓰기](https://medium.com/@rupalsinghal/i-used-git-wrong-for-years-634cb758ac9e)
- **팀의 전달 과정**  [소프트웨어 엔지니어의 역할에 관한 전망 · 공개 미리보기](https://levelup.gitconnected.com/the-collapse-of-software-engineer-9796a96b8022) · [엔지니어의 하루에서 코드가 차지하는 부분 · 공개 미리보기](https://medium.com/@patrickkoss/ai-cant-do-95-of-my-job-and-i-m-a-software-engineer-1c4976d6055b) · [개발 속도와 조직 내 대기](https://medium.com/@jekaterina.jegoscenko/your-developers-arent-slow-your-organization-is-7a4b225af271) · [운영 지식은 어디에 남는가 · 공개 미리보기](https://levelup.gitconnected.com/atlassian-laid-him-off-after-8-years-he-responded-by-giving-away-everything-he-knew-46ff04017019) · [티켓과 실행 맥락을 연결하기](https://medium.com/@balajibal/the-death-of-agile-jira-and-confluence-re-architecting-software-delivery-370044e5976a)
