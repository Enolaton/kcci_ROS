# Change: 라즈베리파이 2번(파이2)을 판단·통신 허브로 구성 (ROS2·Docker 없음)

(이전 이름 `add-jetson-hub`. 2026-12-03 구성 변경으로 Jetson Nano를 폐기하고 라즈베리파이 2대로 바꿨다. 2026-12-07에 파이1·파이2 모두 **ROS2와 Docker를 쓰지 않기로** 했다. 기준: `docs/plan.md`)

## Why
복도 자율 주행의 판단(라이다 기반 상태 머신, 사람 인식)은 파이2(Raspberry Pi 5, Raspberry Pi OS)에서 실행한다.
로봇은 Foxy(Ubuntu 20.04)를 유지하고, 파이1·파이2에는 ROS2를 설치하지 않으므로 파이2는 로봇의 **rosbridge(WebSocket)** 로 로봇 토픽을 사용한다.

## What Changes
- 파이2 실행 환경: Python 환경(venv), OpenCV, WebSocket 라이브러리 (ROS2·Docker 없음)
- 파이2 ↔ 로봇 연결: 로봇에 `rosbridge_suite`를 올려 파이2 프로그램이 `/scan`·`/odom`·`/imu`를 구독하고 `/cmd_vel_auto`를 발행 (게이트 12/10, 설치 가능 여부와 지연은 **[추정, 시험 필요]**)
- 1단계 통신 시험: 파이1(카메라) → 파이2 영상·가공 값 전송 방식 비교와 선택 (RTSP / WebSocket / ZeroMQ 등, 지연·손실·CPU 기록)
- 기준선(`verify-robot-baseline`)의 토픽 수신을 파이2에서 재현
- 부팅 시 자동 시작(systemd)과 연결 점검 스크립트(`check_link.sh`)

## Impact
- Affected specs: `pi-hub` (신규, 이전 `jetson-hub`)
- Affected code: 파이2 환경 설정·스크립트 `hub/` (기존 STELLA 패키지 무수정), 로봇에 rosbridge 실행 설정
- Depends on: `verify-robot-baseline`
- Blocks: `add-corridor-autonomy`, `add-web-remote-control`
