# Change: Windows 웹 관제 (파이1 웹 서버: 상태·자동 시작·정지·비상정지)

(이름은 유지하되 범위는 2026-12-03 구성 변경에 맞춰 줄였다: 수동 조종, 지도·목표 지정, 외부 접속(Tailscale)은 범위에서 제외. 기준: `docs/plan.md`)

## Why
Windows 브라우저에서 로봇의 상태를 확인하고 자동 주행을 시작·정지하고 비상정지를 할 수 있어야 한다.
최종(3단계) 구성은 PC(웹 클라이언트) ↔ 파이1(웹 서버) ↔ 파이2(판단) ↔ 로봇이며,
로봇·판단 데이터가 웹 서버를 거친다. 안전 로직은 로봇의 `add-robot-safety`가 맡는다.

## What Changes
- **파이1:** `stella_web` 웹 서버 — 상태 조회, 자동 시작·정지, 비상정지 API, 토큰 인증 (3단계, 12/17~)
- **파이1:** 관제 — 구간별 연결 상태(PC↔파이1, 파이1↔파이2, 파이2↔로봇), 센서 상태, 이벤트 로그
- **Windows:** 브라우저 UI — 상태 표시, 자동 시작·정지, 비상정지, 정지 이유·거리 표시
- 파이1 ↔ 로봇·파이2 연결 방식(ROS2 DDS, rosbridge/WebSocket/MQTT 등 후보. 파이1은 Ubuntu 24.04라 Jazzy 설치 가능)은 1단계 통신 시험 결과로 정한다 **[미정]**

## Impact
- Affected specs: `web-remote-control`, `monitoring`, `remote-access`(인증만)
- Affected code: 신규 `web/` (`api/`, `ui/`), `tools/mock_robot/`
- Depends on: `add-corridor-autonomy`(`/auto_state`·`/auto_enable`), `add-robot-safety`(`/estop`, 통합 시험), `add-pi-hub`(파이 간 통신 선택)
- 개발 초기에는 `tools/mock_robot`으로 로봇 없이 PC에서 진행한다
