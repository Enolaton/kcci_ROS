# Change: Windows 웹 원격 조종·관제 (Jetson 웹 서버)

## Why
Windows 브라우저에서 로봇을 조종하고 상태를 확인할 수 있어야 한다.
구성은 Windows(웹 클라이언트) ↔ Jetson Nano(웹 서버·관제) ↔ 로봇이며, 안전 로직은 로봇의 `add-robot-safety`가 맡는다.

## What Changes
- **Jetson:** `stella_web`(FastAPI + rclpy) — 조종 WebSocket, 상태·비상정지 API, 토큰 인증
- **Jetson:** 관제 — 구간별 연결 상태, 알림·로그 (선택)
- **Windows:** 브라우저 UI — 조이스틱, 비상정지, 상태 표시, 지도·목표 지정 (선택)
- **외부 접속(선택):** Jetson에 Tailscale

## Impact
- Affected specs: `web-remote-control`, `remote-access`, `monitoring`
- Affected code: 신규 `web/` (`api/`, `ui/`), `tools/mock_robot/`
- Depends on: `add-robot-safety`(통합 시험), `add-jetson-hub`(Jetson 배포)
- 개발 초기에는 `tools/mock_robot`으로 로봇 없이 진행한다
