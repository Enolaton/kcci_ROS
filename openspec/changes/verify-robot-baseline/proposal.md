# Change: 현재 구성(Ubuntu 원격 PC ↔ 로봇) 기준선 확인

## Why
목표 구성(로봇 ↔ 파이1 ↔ 파이2, PC는 파이1에 접속)으로 옮기기 전에, 현재 구성이 실제로 동작하는지와
설계에 필요한 실측값을 확보해야 한다. 특히 `cmd_vel`이 끊겼을 때 로봇이 어떻게 동작하는지가
안전 설계(`stella_safety`)의 근거가 된다.

## What Changes
- 로봇·네트워크 사전 점검 (ROS2 이미지, IP 고정, AP 격리, Wi-Fi 절전)
- 현재 Ubuntu 원격 PC에서 bringup, 토픽 수신, teleop 동작 확인
- `cmd_vel` 중단 시 동작, 로봇 CPU·메모리 여유 실측
- 결과를 `docs/baseline.md`에 기록 (이후 단계의 비교 기준)

## Impact
- Affected specs: `robot-baseline` (신규)
- Affected code: 없음 (측정·문서화만). 기존 STELLA 패키지 무수정
- 이후 change `add-pi-hub`, `add-web-remote-control`이 이 결과에 의존한다
