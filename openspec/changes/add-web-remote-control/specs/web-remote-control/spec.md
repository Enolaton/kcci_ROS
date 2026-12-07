## ADDED Requirements

### Requirement: Browser Auto Start and Stop
사용자는 별도 설치 없이 브라우저에서 자동 주행을 시작·정지 SHALL 할 수 있다.

#### Scenario: 자동 시작
- **WHEN** 사용자가 웹 UI에서 자동 시작을 누르면
- **THEN** 웹 서버가 자동 모드를 켜고 그 이후에만 `/cmd_vel_auto`가 나간다

#### Scenario: 정지
- **WHEN** 사용자가 자동 정지를 누르면
- **THEN** 자동 모드가 꺼지고 로봇이 즉시 멈춘다

### Requirement: Robot Status Monitoring
웹 서버는 자동 주행 상태, 정지 이유와 거리, 로봇 위치(odom), 속도, 안전 상태를 조회하는 API를 제공 SHALL 한다.

#### Scenario: 상태 조회
- **WHEN** 클라이언트가 `GET /api/status`를 요청하면
- **THEN** 자동 상태(`state`, `reason`, 전방 거리, 사람 감지 여부), x, y, yaw, 선속도, 각속도, 비상정지 상태를 JSON으로 반환한다

### Requirement: Emergency Stop from Web
웹 UI는 비상정지 버튼을 제공하고 요청을 로봇 안전 노드로 전달 SHALL 한다.

#### Scenario: 비상정지
- **WHEN** 사용자가 비상정지 버튼을 누르면
- **THEN** `/estop` 호출 결과가 반환되고 화면에 비상정지 상태가 표시된다
