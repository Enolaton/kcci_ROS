# Change: Windows 웹 관제 (파이1 웹 서버: 상태·자동 시작·정지·비상정지)

(이름은 유지하되 범위는 2026-12-03 구성 변경에 맞춰 줄였다: 수동 조종, 지도·목표 지정, 외부 접속(Tailscale)은 범위에서 제외. 기준: `docs/plan.md`)

## Why
Windows 브라우저에서 로봇의 상태를 확인하고 자동 주행을 시작·정지하고 비상정지를 할 수 있어야 한다.
최종 구성은 PC(웹 클라이언트) ↔ 서버(파이1: 웹·중계) ↔ 판단(파이2)이고, 서버 ↔ 로봇이다. 판단은 로봇과 직접 연결하지 않으며 로봇·판단 데이터는 모두 서버를 거친다(2026-12-10 확정). 안전 로직은 로봇의 `add-robot-safety`가 맡는다.

## What Changes
- **서버(파이1):** `stella_web` 웹 서버 — 상태 조회, 자동 시작·정지, 비상정지 API, 토큰 인증, 브라우저 끊김 판정 (규약 C)
- **서버(파이1):** 관제 — 구간별 연결 상태(`pc_pi1`, `pi1_robot`, `pi1_pi2`), 센서 상태, 이벤트 로그. 로봇·판단 중계기는 `add-pi-hub`에 있다
- **Windows:** 브라우저 UI — 상태 표시, 자동 시작·정지, 비상정지, 정지 이유·거리 표시
- 서버 ↔ 로봇은 rosbridge(규약 A, 12/10 게이트), 서버 ↔ 판단은 WebSocket(규약 B)이다. 파이1은 ROS2를 쓰지 않는다

## Impact
- Affected specs: `web-remote-control`, `monitoring`, `remote-access`(인증만)
- Affected code: 신규 `web/` (`api/`, `ui/`), `tools/mock_robot/`
- Depends on: 규약 A·B·C 확정, `add-pi-hub`(중계기·재연결), `add-corridor-autonomy`(`state`·`enable`), `add-robot-safety`(`/estop`, 통합 시험)
- 개발 초기에는 `tools/mock_robot`으로 로봇 없이 PC에서 진행한다
