# Change: 장치 연결 (로봇 rosbridge, 서버 중계기, 파이 환경)

(폴더 이름은 `add-pi-hub`로 유지한다. 이전 이름은 `add-jetson-hub`. 2026-12-03에 Jetson Nano를 폐기하고 라즈베리파이 2대로 바꿨고, 2026-12-07에 파이1·파이2 모두 **ROS2와 Docker를 쓰지 않기로** 했다. 2026-12-10에 **판단(파이2)은 로봇과 직접 연결하지 않고 서버(파이1)를 거치는 구조**로 확정하면서, 이 change의 범위를 "파이2가 로봇에 직접 붙는 허브"에서 "장치 사이 연결"로 바꿨다. 기준: `docs/plan.md`, `docs/interfaces.md`)

## Why
최종 구조는 로봇 ↔ 서버(파이1) ↔ 판단(파이2)이다. 로봇은 Foxy(Ubuntu 20.04)를 유지하고 파이1·파이2에는 ROS2를 설치하지 않으므로, 서버는 로봇의 **rosbridge(WebSocket, 규약 A)** 로 로봇 토픽을 쓰고, 판단은 서버와 **WebSocket(규약 B)** 으로만 통신한다. 각 영역이 가짜 상대로 먼저 개발한 뒤 짝별로 붙일 수 있도록, 장치 사이 연결을 한 곳에서 정의하고 시험한다.

## What Changes
- **로봇 영역:** 로봇에 `rosbridge_suite`를 올리고 파이1에서만 접속을 허용 (게이트 12/10, 설치 가능 여부와 지연은 **[추정, 시험 필요]**), 안 되면 로봇 쪽 Python 중계 프로그램. 로봇 카메라(`stella_camera`) 영상 송출 방식 결정과 구현(목표)
- **서버 영역:** 파이1의 중계기 — 로봇 접속 → 판단에 `sensor` 전달, 판단 `cmd` → 로봇 `/cmd_vel_auto`, 구간별 끊김 감지·재연결, 로봇 영상 → 판단 `frame` 전달(목표), 연결 점검 스크립트
- **판단 영역:** 파이2 실행 환경(Python venv, OpenCV, WebSocket 라이브러리, ROS2·Docker 없음)과 자동 시작
- **공통:** 1단계 파이1(카메라 모듈) → 파이2 영상 전송 시험 기록, 시간 동기화, 구간별 지연·손실 측정, 짝별 통합(로봇↔서버, 서버↔판단)

## Impact
- Affected specs: `pi-hub` (이름 유지, 요구사항을 서버 경유 구조로 변경)
- Affected code: `web/`(중계기), `robot/`(rosbridge 실행 설정), `hub/`(파이2 환경), `tools/check_link.sh` (기존 STELLA 패키지 무수정)
- Depends on: `verify-robot-baseline`, 규약 A·B 확정(`add-robot-safety` 1.1, `add-corridor-autonomy` 1.1)
- Blocks: `add-corridor-autonomy`의 실주행 시험, `add-web-remote-control`의 상태 표시·통합 시험
