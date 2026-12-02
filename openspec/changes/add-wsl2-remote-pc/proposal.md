# Change: Windows(WSL2)를 STELLA N2 원격 PC로 사용

## Why
공식 매뉴얼은 Ubuntu 20.04 원격 PC를 전제로 한다. Windows 사용자가 별도 리눅스 PC 없이
SLAM(Cartographer)·Nav2·RViz·teleop을 사용할 수 있어야 한다. (아키텍처 안 A)

## What Changes
- WSL2 Ubuntu 20.04 + ROS2 Foxy + `STELLA_REMOTE_PC_ROS2_N2` 원격 PC 환경 구축
- WSL2 `networkingMode=mirrored` 및 Windows/Hyper-V 방화벽 설정으로 DDS 통신 확보
- 멀티캐스트가 불가한 망을 위한 Fast DDS unicast(Discovery Server) 대체 설정
- 로봇·PC 간 `ROS_DOMAIN_ID`, RMW, 시간 동기화 표준화
- 환경 점검 스크립트(`check_link.sh`) 제공

## Impact
- Affected specs: `wsl2-remote-pc` (신규)
- Affected code: 로봇 측 `~/.bashrc` 환경변수, WSL2 측 설정 파일/스크립트 (기존 STELLA 패키지 코드 변경 없음)
