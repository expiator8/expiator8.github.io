---
slug: open-source-maintenance-and-checks
title: "서비스를 오래 운영하려면 누가 무엇을 확인해야 할까"
date: 2026-07-09
description: "라이브러리 유지, 결함 신고, 서비스 권한을 실제 사례의 검증 범위로 나눠 읽습니다."
categories: [Software]
tags: [개발 노트]
---

일정 서비스 이용자가 ‘2월 29일 종일 행사가 28일로 나옵니다’라고 알려왔다. 달력 라이브러리를 최근에 올리기는 했다. 그렇다고 곧바로 그 프로젝트에 결함 신고를 보내면, 유지보수자는 어떤 버전에서 어떤 입력이 잘못됐는지 처음부터 다시 물어야 한다. 누구에게 보낼 문제인지 정하려면 날짜 하나가 변하는 지점을 찾으면 된다.

## 하루가 달라지는 지점을 세 번 본다

다음은 달력 가져오기를 가정한 예다. 입력에는 시각이나 시간대가 없는 종일 일정이 들어 있다. 달력 형식에서 이 값은 현지 시각으로 바꿀 특정 순간이 아니다. 어느 지역에서 화면을 열어도 행사가 시작하는 달력 날짜는 2월 29일이다. [iCalendar의 DATE와 DATE-TIME 정의](https://www.rfc-editor.org/rfc/rfc5545#section-3.3.4)

| 확인 지점 | 예시 값 | 알 수 있는 것 |
| --- | --- | --- |
| 가져온 일정 원본 | `DTSTART;VALUE=DATE:20240229` | 생산자는 종일 일정의 시작 날짜를 보냈다 |
| 라이브러리가 돌려준 값 | 날짜형 `2024-02-29` | 입력의 종류와 날짜가 파서를 통과했다 |
| 서비스가 화면에 넘긴 값 | `2024-02-29T00:00:00Z` | 서비스가 날짜를 UTC 자정의 순간으로 바꿨다 |

자정 UTC를 UTC−08:00에서 보면 2월 28일 16시다. 이 예에서 화면이 그 날짜를 보여주는 것은 시간대 변환의 예상 결과다. 고칠 곳은 종일 일정을 특정 순간으로 바꾼 서비스 코드다. 날짜는 날짜대로 보존하고, 시각을 가진 일정만 지역 시간대로 표시한다. 고친 뒤에는 서로 다른 시간대 두 곳에서 종일 일정이 같은 날짜인지 확인한다. 별도로 UTC 자정에 실제로 시작하는 시간 지정 일정은 두 화면에서 서로 다른 현지 시각으로 나와야 한다. 종일 일정의 수정이 시간 지정 일정까지 바꿔 버리는 실수를 잡는 대조군이다.

![로스앤젤레스 시간대의 FullCalendar. 종일 행사는 2월 29일 목요일 상단에, 같은 날짜의 UTC 자정 일정은 28일 수요일 16시에 나타난다.](/img/development-notes/fullcalendar-all-day-local-time.png)

*실제 FullCalendar 6.1.19에 날짜만 있는 값과 UTC 자정 값을 각각 넣어 캡처했다. 로스앤젤레스에서는 두 일정이 서로 다른 날짜 칸에 들어간다. 같은 입력을 서울에서 열면 종일 행사는 여전히 29일이고, 시간 지정 일정만 29일 09시로 옮겨진다. 이 두 값을 비교하면 서비스가 날짜를 시각으로 바꿨을 때의 결과를 재현할 수 있다. [사용한 FullCalendar 버전](https://github.com/fullcalendar/fullcalendar/releases/tag/v6.1.19) · [MIT 라이선스](https://github.com/fullcalendar/fullcalendar/blob/v6.1.19/LICENSE.md)*

## 수정할 사람에게 어떤 증거가 필요한가

같은 작은 입력으로 서비스 코드 없이 파서를 불렀는데 이미 2월 28일이 나온다면 신고 대상이 달라진다. 그때는 입력 한 건, 기대한 날짜와 실제 반환값, 라이브러리 버전, 시간대를 함께 전달한다. 버전을 바꾸기 전후 같은 현상이 나는지 확인하면 최신 변경 때문에 생겼다는 추측도 걷어낼 수 있다. 고객 일정은 새로 만든 최소 예시로 대체해도 이 질문에 답할 수 있다. 라이브러리 담당자는 파서를, 서비스 담당자는 가져오기와 표시를 확인하게 되어 같은 조사에 두 사람의 시간을 쓰지 않는다.

보안에 해당하는 제보는 프로젝트가 안내하는 비공개 채널에서 처리한다. 예컨대 접근 제어를 수정하는 팀이라면 제품에서 정한 소유자별 허용 범위와 거부 시 데이터가 응답에 포함되지 않는지를 검수 기준으로 적을 수 있다. curl의 유지보수자가 직접 쓴 글은 사실 확인 없이 길게 작성된 제보를 걸러 내는 데도 시간이 든다고 설명한다. 제목의 심각성보다 증빙과 확인 범위를 전달하는 일이 먼저다. [curl의 보안 제보 절차](https://curl.se/dev/vuln-disclosure.html) · [Daniel Stenberg의 유지보수 기록](https://daniel.haxx.se/blog/2025/08/18/ai-slop-attacks-on-the-curl-project/)

## 더 읽기

- [curl 유지보수자의 사례 · 공개 부분](https://canartuc.medium.com/10-billion-devices-run-his-code-he-maintains-it-alone-now-ai-is-attacking-him-45fff2d62cf4)은 많은 제품이 의존하는 도구의 유지보수 시간을, [MediaWiki와 기여자 조직](https://medium.com/regarding-wikipedia/wikipedia-is-doing-the-capitalist-thing-56a393232943)는 MediaWiki에서 기여자의 피드백이 전달되는 구조를 살펴본다. [3D 프린팅과 오픈소스 라이선스 · 공개 부분](https://canartuc.medium.com/a-4-billion-empire-broke-open-source-they-threatened-one-developer-it-backfired-da390a20bc1f)는 코드를 다시 배포하는 사람이 따로 책임져야 하는 라이선스 조건을 다룬다.
- [FastAPI 서비스의 권한 검토 회고 · 공개 부분](https://medium.com/@rameshkannanyt0078/i-hired-a-penetration-tester-to-attack-my-fastapi-app-he-owned-everything-in-45-minutes-b66818704f6b)은 서비스가 보장할 접근 권한을 배포 후 확인한 경험이다. [설명서 없는 바이너리 해석 사례 · 공개 부분](https://kotrotsos.medium.com/we-pointed-an-ai-at-raw-binary-files-from-1986-662ba30120f3)은 오래된 바이너리를 해석할 때 실제 바이트에서 확인한 내용과 도구의 추정을 나누는 사례다.
