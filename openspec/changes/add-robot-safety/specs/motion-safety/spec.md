## ADDED Requirements

### Requirement: Command Timeout Stop on Robot
로봇의 `stella_safety`는 유효한 이동 명령이 0.5초 이상 수신되지 않으면 `/cmd_vel`에 0 속도를 발행 SHALL 한다.

#### Scenario: Windows 연결 끊김
- **WHEN** 사용자가 조종 중 브라우저 탭을 닫거나 Windows 네트워크가 끊기면
- **THEN** 0.5초 이내에 로봇이 정지한다

#### Scenario: Jetson 정지
- **WHEN** 조종 중 Jetson이 멈추거나 Jetson과 로봇 사이 네트워크가 끊기면
- **THEN** Jetson의 도움 없이 로봇이 0.5초 이내에 정지한다

### Requirement: Single cmd_vel Publisher
`/cmd_vel`은 `stella_safety`만 발행 SHALL 하며, 웹(`/cmd_vel_web`)과 Nav2(`/cmd_vel_nav`) 입력은 우선순위에 따라 선택된다.

#### Scenario: 수동 조종이 Nav2보다 우선
- **WHEN** Nav2 주행 중 웹 조이스틱 입력이 들어오면
- **THEN** 웹 입력이 `/cmd_vel`로 전달되고 Nav2 입력은 무시된다

### Requirement: Emergency Stop
시스템은 비상정지 상태를 제공 SHALL 하며, 비상정지 중에는 모든 이동 입력을 차단한다.

#### Scenario: 비상정지 발동
- **WHEN** 사용자가 웹 UI의 비상정지 버튼을 누르면
- **THEN** 로봇이 즉시 정지하고 해제 전까지 어떤 입력에도 움직이지 않는다

### Requirement: Velocity Limits
출력 속도는 설정된 최대 선속도·각속도로 제한 SHALL 된다.

#### Scenario: 과도한 입력
- **WHEN** 선속도 1.0 m/s 명령이 들어오면
- **THEN** `/cmd_vel`에는 설정 상한(기본 0.3 m/s)이 발행된다
