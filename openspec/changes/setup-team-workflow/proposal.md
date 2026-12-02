# Change: 팀(3명) 작업 체계 설정

## Why
팀원 3명(HSJ, JSH, CJW)이 12/02~12/23 동안 같은 저장소에서 충돌 없이 작업하고,
진행 상황과 PR 변화를 Slack으로 받아볼 수 있어야 한다. 역할은 기획 허가와 준비물 정리 후 확정한다.

## What Changes
- 브랜치 모델: `main` ← `dev` ← 개인 브랜치(`HSJ`, `JSH`, `CJW`), `main`·`dev` 보호
- 디렉터리 분리(`robot/`, `hub/`, `web/`, `tools/`, `docs/`), PR·이슈 템플릿
- 기획 허가, 준비물 확인, 역할 확정 절차
- Slack: `일일보고`(봇 게시), `pr알림`(GitHub 앱) 설정
- 08:00 보고를 GitHub 기준·담당자별로 변경, 22:00 자동 커밋은 팀 환경에 맞게 변경

## Impact
- Affected specs: `team-workflow` (신규)
- Affected code: `.github/`, 디렉터리 골격, 예약 작업 설정 (제품 코드 변경 없음)
- 이후 모든 change가 이 체계를 전제로 한다 (M0, 12/04까지)
