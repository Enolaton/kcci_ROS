# Change: Jetson Nano를 ROS2 허브(웹 서버·관제 기반)로 구성

## Why
목표 구성에서 Jetson Nano가 현재 Ubuntu 원격 PC의 역할(ROS2 노드, SLAM·Nav2)과
웹 서버·관제 역할을 맡는다. 웹 서버(`stella_web`)가 로봇과 ROS2로 통신하려면
Jetson에서 ROS2 Foxy 환경이 먼저 동작해야 한다.

## What Changes
- Jetson Nano의 OS·ROS2 Foxy 실행 방식 확정 (Docker 컨테이너 또는 Ubuntu 20.04 이미지)
- Jetson ↔ 로봇 DDS 연결 (Discovery Server, `ROS_DOMAIN_ID`, 인터페이스 제한, 시간 동기화)
- 기준선(`verify-robot-baseline`)의 기능을 Jetson에서 재현
- Cartographer·Nav2 구동 가능 여부 측정과 실행 위치 판정
- Jetson 재부팅 시 자동 시작(systemd)과 연결 점검 스크립트(`check_link.sh`)

## Impact
- Affected specs: `jetson-hub` (신규)
- Affected code: Jetson 환경 설정·스크립트 (기존 STELLA 패키지 무수정)
- Depends on: `verify-robot-baseline`
- Blocks: `add-web-remote-control`
