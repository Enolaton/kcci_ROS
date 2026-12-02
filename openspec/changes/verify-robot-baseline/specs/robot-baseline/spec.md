## ADDED Requirements

### Requirement: Baseline Operation Verified
현재 구성(Ubuntu 원격 PC ↔ 로봇)에서 로봇 토픽 수신과 조종이 동작함을 확인 SHALL 한다.

#### Scenario: 토픽 수신
- **WHEN** 로봇에서 `stella_bringup`이 실행 중이고 원격 PC에서 `ros2 topic list`를 실행하면
- **THEN** `/cmd_vel`, `/odom`, `/scan`, `/imu`, `/tf`가 나타나고 `/odom`과 `/scan`의 수신 주기가 기록된다

#### Scenario: 키보드 조종
- **WHEN** 바퀴를 띄운 상태에서 `teleop_keyboard`로 전진 명령을 보내면
- **THEN** 바퀴가 회전하고 `/odom` 값이 변한다

### Requirement: Command Loss Behavior Recorded
`cmd_vel` 입력이 중단되었을 때의 로봇 동작을 실측해 기록 SHALL 한다.

#### Scenario: 단발 명령 후 중단
- **WHEN** `/cmd_vel`에 속도 명령을 1회만 발행하고 이후 발행을 중단하면
- **THEN** 로봇이 정지하는지 계속 움직이는지가 `docs/baseline.md`에 기록된다

### Requirement: Resource Baseline Recorded
로봇의 bringup 상태 자원 사용량을 기록 SHALL 한다.

#### Scenario: 자원 측정
- **WHEN** 로봇에서 bringup만 실행하고 `top`으로 관찰하면
- **THEN** CPU와 메모리 사용률이 기록되어 `stella_safety` 추가 가능 여부 판단에 쓰인다
