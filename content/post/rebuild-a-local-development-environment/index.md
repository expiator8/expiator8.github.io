---
slug: rebuild-a-local-development-environment
title: "새 체크아웃에서 같은 개발 환경을 다시 만드는 법"
date: 2026-11-19
description: "Python과 Node 프로젝트가 새 작업 폴더에서 실패할 때 실행 파일, 잠금 파일, 빌드 도구를 순서대로 확인합니다."
categories: ["Software"]
tags: ["Python", "Docker"]
---

같은 커밋을 내려받았는데 한 컴퓨터에서는 테스트가 통과하고, 다른 컴퓨터에서는 모듈을 찾을 수 없다고 합니다. 설치를 반복하기 전에 두 컴퓨터에서 세 가지를 비교하면 원인을 좁힐 수 있습니다. 어느 런타임이 프로그램을 실행했는지, 어떤 의존성 버전이 골라졌는지, 빌드 도구가 필요한 시점에 설치돼 있었는지입니다. [핫픽스를 위해 `git worktree`로 새로 연 작업 폴더](/p/hotfix-in-a-worktree/)도 원래 폴더의 설정과 설치된 패키지를 물려받지 않으므로 같은 순서로 확인합니다.

## 어떤 Python이 실행됐는지 확인하기

Python 프로젝트에서는 가상환경을 만든 Python과 패키지를 설치한 pip가 같은 환경인지부터 확인합니다. `python -m venv .venv`는 이 명령을 실행한 Python을 바탕으로 가상환경을 만듭니다. 그래서 원하는 인터프리터를 먼저 선택해야 합니다. macOS나 Linux의 셸에서는 가상환경을 활성화하지 않고도, 아래처럼 가상환경의 Python이 어느 pip를 쓰는지 확인할 수 있습니다.

```sh
python --version
python -m venv .venv
.venv/bin/python -m pip --version
```

마지막 줄이 출력하는 경로가 방금 만든 `.venv` 폴더 안에 있는지 봅니다. 전역 `pip`로 설치한 패키지는 가상환경 밖에 들어갑니다. 그래서 설치는 성공해도, 가상환경의 Python으로 실행한 앱은 그 패키지를 찾지 못합니다. 가상환경 안의 스크립트에는 실행 파일의 절대 경로가 들어 있으므로, 다른 폴더로 옮길 때는 다시 만드는 편이 확실합니다. [Python venv 문서](https://docs.python.org/3/library/venv.html)

Poetry 프로젝트라면 저장소의 `pyproject.toml`과 `poetry.lock`을 함께 확인합니다. `pyproject.toml`에는 허용하는 의존성 범위가, `poetry.lock`에는 그 범위에서 실제로 고른 버전이 기록됩니다. 잠금 파일이 있는 작업 폴더에서 `poetry install`을 실행한 뒤 `poetry run python --version`을 실행하면 실제로 사용한 환경을 확인할 수 있습니다. 환경을 재현하려는 시점에 `poetry update`부터 실행하면 잠금 파일의 버전이 새로 정해져 비교 대상이 달라집니다. [Poetry의 의존성 설치](https://python-poetry.org/docs/basic-usage/)

## 프런트엔드에서 빌드 도구가 사라지는 경우

Node 프로젝트도 런타임 버전, 잠긴 의존성, 빌드 도구를 차례로 확인합니다. `.nvmrc`(프로젝트가 쓰는 Node 버전을 적은 파일)와 `package-lock.json`을 쓰는 저장소라면 `nvm use`로 런타임을 고릅니다. 해당 버전이 설치돼 있지 않으면 `nvm install`로 준비합니다. 이어서 `npm ci`로 잠금 파일에 적힌 의존성을 설치하고 `npm run build`를 실행합니다. Vite로 앱을 새로 만드는 스캐폴딩 명령은 기존 저장소를 복원하는 과정에는 필요하지 않습니다. [nvm의 .nvmrc 사용법](https://github.com/nvm-sh/nvm#nvmrc) · [npm ci](https://docs.npmjs.com/cli/commands/npm-ci) · [Vite 시작하기](https://vite.dev/guide/)

빌드 도구는 개발 의존성을 빼고 설치할 때 사라질 수 있습니다. Vite가 개발 의존성(devDependencies)인데 빌드 단계에서 `npm ci --omit=dev`를 실행하면, 잠금 파일이 정확해도 빌드 실행 파일은 설치되지 않습니다. 정적 사이트라면 빌드 단계에는 Vite를 설치하고, 서빙 단계에는 완성된 정적 파일만 넘길 수 있습니다.

컨테이너에서도 실제로 무엇이 실행 중인지 확인합니다. 새 이미지를 빌드했는데 화면이 그대로라면 `docker ps`로 현재 요청을 받는 컨테이너를 찾습니다. 그다음 `docker inspect`로 그 컨테이너의 이미지 ID를 새 이미지와 비교합니다. 같은 태그로 이미지를 다시 빌드해도 이미 실행 중인 컨테이너의 내용까지 교체되지는 않습니다.

새 체크아웃에서 실패하면 설치를 반복하기 전에 실행된 런타임, 고른 의존성 버전, 빌드 도구의 설치 여부를 차례로 확인합니다.
