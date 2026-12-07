# Change: 로봇 안전 노드 `stella_safety`

## Why
`stella_md_node`는 `/cmd_vel`이 끊겨도 마지막 속도를 계속 보내는 구조로 추정된다 (실측은 `verify-robot-baseline` 2.1).
파이·웹·네트워크 어느 쪽이 멈춰도 **로봇 스스로 서야** 하므로, 안전 로직은 로봇 안에 있어야 한다.

## What Changes
- 로봇(ODROID)에 `stella_safety` ROS2 패키지 추가: `/cmd_vel`의 유일한 발행자
- 입력 선택(비상정지 > 자동 주행 `/cmd_vel_auto`), 0.5초 타임아웃 정지, 속도 제한, 비상정지 서비스, (결정 시) 전방 근접 정지
- 기존 `stella_md`는 수정하지 않는다

## Impact
- Affected specs: `motion-safety` (신규)
- Affected code: 신규 `robot/stella_safety/`
- Depends on: `verify-robot-baseline` 2.1(cmd_vel 중단 동작), 2.2(로봇 자원)
- Blocks: `add-corridor-autonomy`의 로봇 연동, `add-web-remote-control`의 통합 시험
