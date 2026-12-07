---
slug: git-index-and-working-tree
title: ".gitignore에 적은 파일이 계속 변경 목록에 뜨는 이유"
date: 2026-11-19
description: "작업 폴더, 인덱스, 마지막 커밋을 비교해 무시 규칙과 편집기의 변경 표시를 해석합니다."
categories: ["Software"]
tags: ["Git"]
---

실행할 때마다 내용이 달라지는 `local-report.json`을 `.gitignore`에 적었습니다. 그런데 다음 날에도 VS Code가 이 파일을 수정된 파일로 표시합니다. `.gitignore`의 규칙은 Git이 아직 추적하지 않는 파일에만 적용됩니다. 그래서 가장 먼저 확인할 것은 이 파일이 이미 Git의 인덱스에 들어 있는지입니다. 인덱스(스테이징 영역)는 다음 커밋에 들어갈 내용을 모아 두는 곳입니다.

## 두 비교의 기준점

Git은 파일 상태를 두 번 비교하고, `git status --short`의 두 칸이 그 결과입니다. 왼쪽 칸은 인덱스와 마지막 커밋의 차이, 오른쪽 칸은 작업 폴더와 인덱스의 차이입니다. ` M`이면 파일을 고친 뒤 아직 그 변경을 스테이징하지 않은 상태입니다. `MM`도 나올 수 있습니다. 일부 수정을 스테이징한 뒤 같은 파일을 더 수정하면 두 비교 모두에서 차이가 생기기 때문입니다.

```sh
git ls-files -- local-report.json
git diff -- local-report.json
git diff --cached -- local-report.json
```

첫 명령에 파일명이 나오면 Git이 추적하는 파일입니다. `git diff`는 아직 작업 폴더에만 있는 변경을, `git diff --cached`는 인덱스에 담겨 다음 커밋에 들어갈 변경을 보여 줍니다. 편집기의 추가·수정·삭제 표시는 이 상태를 보여 줄 뿐이므로, 표시 색을 바꿔도 Git의 상태는 그대로입니다. [Git status](https://git-scm.com/docs/git-status) · [VS Code 소스 제어](https://code.visualstudio.com/docs/sourcecontrol/overview)

![VS Code의 변경 비교에서 수정 묶음 둘 사이에 각각 스테이징 버튼이 있고 위쪽 버튼에 Stage Block 도움말이 표시된 화면](/img/development-notes/vscode-stage-specific-lines.png)

*Microsoft의 공식 화면입니다. 비교 창 중앙에서 위쪽 더하기 버튼을 누르면 위쪽 수정 묶음만 스테이징됩니다. 아래쪽 수정은 작업 폴더에만 남아 있으므로, 한 파일이 커밋할 변경과 아직 스테이징하지 않은 변경 양쪽에 나타날 수 있습니다. [VS Code 문서 원본](https://code.visualstudio.com/docs/sourcecontrol/staging-commits#_stage-specific-lines-or-code-blocks) · [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/)*

## 다음 커밋부터 추적을 끝내는 경우

이미 추적 중인 파일을 무시하려면 `.gitignore`에 규칙을 적고, 인덱스에서도 그 파일을 빼야 합니다. 팀이 생성 파일을 공유하지 않기로 했다면 `.gitignore`에 규칙을 적고 `git rm --cached -- local-report.json`으로 해당 경로만 인덱스에서 제거합니다. 내 작업 폴더의 파일은 그대로 남습니다. 하지만 다음 커밋에는 추적 중이던 파일을 삭제하는 변경이 들어갑니다. 이 커밋을 받은 다른 사람의 작업 폴더에서는 그 파일이 삭제됩니다. 각자 보관해야 하는 파일이라면 커밋을 받기 전에 사본을 준비합니다. [Git ignore](https://git-scm.com/docs/gitignore) · [Git rm](https://git-scm.com/docs/git-rm)

아직 추적되지 않은 파일이 어떤 무시 규칙에 걸리는지 알고 싶다면 `git check-ignore -v -- local-report.json`을 씁니다. 출력에는 규칙을 적은 파일과 줄이 함께 나옵니다. 팀 전체에 필요한 규칙은 저장소의 `.gitignore`에, 나만 쓰는 도구의 생성 파일은 로컬의 `.git/info/exclude`에 두면 됩니다.

`.gitignore`에 적은 파일이 변경 목록에 계속 뜬다면 먼저 `git ls-files`로 추적 중인지 확인합니다. 추적 중이라면 인덱스에서 빼야 무시 규칙이 적용됩니다.
