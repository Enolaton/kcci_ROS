# Change: 라즈베리파이 2번(파이2)을 ROS2 판단 허브로 구성

(이전 이름 `add-jetson-hub`. 2026-12-03 구성 변경으로 Jetson Nano를 폐기하고 라즈베리파이 2대로 바꿨다. 기준: `docs/plan.md`)

## Why
복도 자율 주행의 판단(라이다 기반 상태 머신, 사람 인식)은 파이2(Raspberry Pi 5, Raspberry Pi OS)에서 실행한다.
파이2가 로봇과 ROS2로 통신하려면 ROS2 환경이 먼저 동작해야 한다. 로봇은 Foxy(Ubuntu 20.04)를 유지하고,
파이2의 Raspberry Pi OS는 ROS2 공식 패키지와 Foxy를 직접 지원하지 않을 가능성이 높다 **[추정]**.

## What Changes
- 파이2의 ROS2 환경 확정: **Pi OS 직접 설치 시험(Jazzy, 비공식 [추정])**, 안 되면 중계 등 (게이트 12/10)
- 파이2 ↔ 로봇 DDS 연결 (Discovery Server, `ROS_DOMAIN_ID`, 인터페이스 제한, 시간 동기화), 배포판이 다를 때(Jazzy ↔ Foxy) 토픽이 실제로 오가는지 확인
- 1단계 통신 시험: 파이1(카메라) → 파이2 영상·가공 값 전송 방식 비교와 선택 (지연·손실·CPU 기록)
- 기준선(`verify-robot-baseline`)의 토픽 수신을 파이2에서 재현
- 부팅 시 자동 시작(systemd)과 연결 점검 스크립트(`check_link.sh`)

## Impact
- Affected specs: `pi-hub` (신규, 이전 `jetson-hub`)
- Affected code: 파이2 환경 설정·스크립트 `hub/` (기존 STELLA 패키지 무수정)
- Depends on: `verify-robot-baseline`
- Blocks: `add-corridor-autonomy`, `add-web-remote-control`
