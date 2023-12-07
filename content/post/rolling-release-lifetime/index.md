---
slug: rolling-release-lifetime
title: "롤링 배포에서 마지막 요청은 언제 끝날까?"
date: 2026-10-22
description: "컨테이너 교체 중 새 연결, 이미 시작한 요청, 인프라 밖에 남은 작업을 나눠 관찰합니다."
categories: [Software]
tags: [개발 노트]
---

HTTP 연결을 연 직후 배포가 시작됐습니다. 새 서버의 준비 상태 검사가 통과했다는 사실만으로 이전 서버의 느린 파일 다운로드가 끝났는지는 알 수 없습니다. 이때 확인할 대상은 새 서버를 향하는 **다음 요청**과 이전 서버가 아직 처리 중인 **현재 요청**입니다.

## 새 요청을 받을 때와 기존 요청을 마칠 때

롤링 배포에서는 새 인스턴스가 준비되면 기존 인스턴스를 점차 줄입니다. 새 인스턴스가 실제 요청을 감당할 수 있는지와, 교체 중인 두 버전이 같은 DB를 읽을 수 있는지를 따로 확인합니다. Kubernetes에서 종료 신호를 받은 프로세스, 로드 밸런서가 대상을 목록에서 빼는 시점, 이미 연결된 클라이언트는 서로 다른 속도로 움직일 수 있습니다. [롤링 배포·DB·롤백](https://medium.com/@gohilkosha/ship-without-breaking-how-zero-downtime-deployments-actually-work-aa6ccb8a31e7) · [Kubernetes Deployment의 교체 전략 · 미리보기](https://medium.com/write-a-catalyst/kubernetes-deployments-rolling-updates-rollbacks-zero-downtime-deployments-complete-guide-1eee3cc18230) · [파드 종료와 요청 전달의 시간차](https://medium.com/hamburger-berater-team/achieving-zero-downtime-in-kubernetes-d9e3e5b5927c)

배포 도구의 규모가 달라도 점검할 질문은 비슷합니다. Rails와 Kamal을 사용한 사례는 웹·DB·백그라운드 작업이 있는 앱의 교체를 다룹니다. 사설 서버 자동화 사례는 외부 CI에서 실행 환경으로 변경을 전달할 때의 인증과 경로부터 검토합니다. 연결할 수 있는지와 새 앱이 요청을 완수할 수 있는지를 각각 확인합니다. [Rails와 Kamal 배포 사례 · 미리보기](https://codescaptain.medium.com/deploy-rails-8-with-kamal-2-zero-downtime-ci-cd-d6033ec56802) · [사설 서버의 배포 자동화 · 미리보기](https://medium.com/@chandraarcychan/building-a-secure-zero-downtime-ci-cd-pipeline-to-a-private-homelab-f77c8c377bf1)

## 제어 중인 장비는 다음 요청까지 기다려 주지 않는다

물류 설비와 연결된 소프트웨어에서는 HTTP 오류율만으로 현장 상태를 판단하기 어렵습니다. 컨베이어에 이미 들어간 물체가 어디에 있는지, 제어권을 넘기는 동안 어떤 작업이 진행 중인지도 관측해야 합니다. 실행 중 코드를 교체하는 기법을 다룬 글 역시 교체 시점에 실행 중인 작업의 일관성과 복구 가능성을 중요한 제약으로 다룹니다. [물류 설비의 배포와 현장 관측](https://medium.com/@InditexTech/engineering-zero-downtime-deployments-for-large-scale-industrial-automation-3d4a8d00a7fa) · [실행 중 교체와 작업 일관성](https://medium.com/@lanceharvieruntime/zero-downtime-live-patching-dynamic-in-memory-function-replacement-for-mission-critical-edge-086672c2d960)
