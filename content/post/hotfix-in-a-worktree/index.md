---
slug: hotfix-in-a-worktree
title: "개발 중인 변경을 보존하면서 핫픽스 내기"
date: 2026-11-26
description: "운영 태그에서 별도 작업 폴더를 열고, 수정이 다음 릴리스에도 남는지 확인합니다."
categories: ["Software"]
tags: ["Git"]
---

한창 코드를 고치는 중에 운영 버전의 날짜 표기가 잘못됐다는 연락이 왔습니다. 현재 폴더에는 아직 서로 분리하기 어려운 수정이 섞여 있습니다. 이럴 때는 배포된 태그를 출발점으로 별도 작업 폴더를 열면, 원래 폴더를 그대로 둔 채 오류가 발생한 버전을 재현할 수 있습니다.

## 운영 버전을 별도 폴더에 엽니다

운영 버전이 실제로 `v2.4.1`인지 배포 기록에서 먼저 확인합니다. 아래 명령은 로컬에 그 태그가 이미 있다는 가정입니다.

```bash
git worktree add -b fix/date-format ../date-format-fix v2.4.1
git -C ../date-format-fix status --short --branch
git worktree list
```

두 폴더는 커밋과 일반 브랜치 참조를 공유합니다. 작업 파일, 인덱스, 현재 체크아웃한 브랜치는 따로 관리합니다. 새 폴더에는 원래 폴더의 추적되지 않은 설정이나 설치된 패키지가 자동 복사되지 않습니다. Python은 프로젝트에서 정한 인터프리터로 가상환경을 만들고 잠금 파일에 따라 복원합니다. Node 프로젝트에서는 `.nvmrc`가 있다면 `nvm use`로 버전을 맞춘 뒤 잠금 파일에 맞게 설치합니다. 개발 폴더의 의존성을 그대로 가리키면 애초에 재현하려던 환경이 달라질 수 있습니다. [Git worktree](https://git-scm.com/docs/git-worktree)

![VS Code 소스 제어의 Repositories 목록. travel-blog 저장소의 main 행 바로 아래에 signin-experience 작업 트리와 그 브랜치가 따로 보인다.](/img/development-notes/vscode-worktree-repositories.png)

*Microsoft의 VS Code 문서 화면입니다. 위 행을 선택하자 커밋 입력란에도 `main`이 표시됩니다. 핫픽스를 담기 전에는 아래 작업 트리를 선택하고 그 브랜치 이름이 입력란과 맞는지 확인합니다. [VS Code 원본 화면과 사용법](https://code.visualstudio.com/docs/sourcecontrol/branches-worktrees) · [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/)*

## 수정이 끝나는 조건을 정합니다

재현 입력을 작게 하나 고릅니다. 예를 들어 화면에 ‘2026-01-09’로 보여야 하는 날짜가 한 자리 월과 일에서도 제대로 나오는지 확인합니다. 팀원이나 코딩 에이전트에게 위임할 때도 기준 태그, 이 입력, 기대 출력, 실행할 검사를 함께 넘깁니다. 작업을 이어받을 때는 대화 기록과 별도로 실제 브랜치와 변경 파일을 확인합니다.

커밋은 검토자가 변경을 되짚을 수 있을 만큼 좁게 만듭니다. 이 예에서는 `fix(calendar): 한 자리 월과 일의 날짜 표기 수정` 정도면 수정 이유를 찾을 수 있습니다. `git diff --cached`로 담긴 변경을 확인하고, 저장소가 사용하는 릴리스 절차를 거쳐 배포합니다.

## 다음 릴리스에서도 같은 입력을 확인합니다

현재 운영 브랜치와 다음 릴리스 브랜치가 갈라져 있다면 수정이 양쪽에 들어갔는지 확인합니다. 머지로 이력을 공유할 수 있으면 수정 커밋이 다음 릴리스의 조상인지 확인할 수 있습니다. 체리픽한 커밋에는 새 해시가 생기므로 이 경우에는 해당 브랜치에서 변경 내용과 재현 입력의 결과를 확인합니다.

공유 브랜치에 반영한 수정을 취소할 때 `git revert <커밋>`은 반대 변경을 새 커밋으로 남깁니다. 긴급 수정이 취소되어야 할 브랜치도 각각 확인합니다. 마지막으로 새 폴더의 수정이 모두 커밋되고 필요한 브랜치에 반영됐는지 확인한 뒤 `git worktree remove ../date-format-fix`로 작업 폴더를 정리합니다. [Git revert](https://git-scm.com/docs/git-revert)
