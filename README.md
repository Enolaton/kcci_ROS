<p align="center"><img src="docs/assets/logo.svg" width="120" alt="logo"></p>

# kcci_ROS

STELLA N2(ROS2 Foxy, ODROID-C4)가 복도에서 장애물·사람을 감지해 정지하고 방향을 바꿔 돌아가는 자율 주행 시연을 만드는 프로젝트입니다.
구성: **PC(브라우저) ↔ 라즈베리파이 1번(웹 서버) ↔ 라즈베리파이 2번(판단) ↔ 이동로봇(ODROID)**. 기간: 2026-12-07 ~ 12-23.

## 문서
| 문서 | 내용 |
|---|---|
| [docs/plan.md](docs/plan.md) | 계획서: 범위, 성공 기준, 체크리스트, 위험, 검증 계획 |
| [docs/roadmap.md](docs/roadmap.md) | 일정: 마일스톤, 주간 계획, 의사결정 시점 |
| [docs/architecture.md](docs/architecture.md) | 시스템 구성 (현재 → 목표 4계층), 네트워크, 안전 계층 |
| [docs/interfaces.md](docs/interfaces.md) | 토픽·웹 API 계약 (초안) |
| [docs/team.md](docs/team.md) | 팀 운영: 브랜치, PR, Slack |
| [openspec/project.md](openspec/project.md) | 프로젝트 맥락과 구조 결정 |
| [openspec/changes/](openspec/changes) | 작업 정의 (담당·기한·예상·완료 기준) |

## 디렉터리
`robot/`(로봇), `hub/`(파이2 판단), `web/`(웹 서버·UI), `tools/`(점검·가짜 로봇), `docs/`, `openspec/`

## 작업 단위 (OpenSpec change)
`setup-team-workflow` → `verify-robot-baseline` → `add-jetson-hub`(→ `add-pi-hub` 예정) · `add-robot-safety` → `add-corridor-autonomy`(신설 예정) → `add-web-remote-control`

## 브랜치
`main` ← `dev` ← 개인 브랜치(`HSJ`, `JSH`, `CJW`). PR로만 병합합니다.

## 상태
1단계(파이 간 통신 시험)를 시작했습니다. 진행률은 `openspec list`로 확인합니다.
