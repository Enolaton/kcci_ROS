## ADDED Requirements

### Requirement: Browser Teleoperation
사용자는 별도 설치 없이 브라우저에서 WebSocket으로 로봇을 조종할 수 SHALL 있다.

#### Scenario: 조이스틱 조종
- **WHEN** 사용자가 웹 UI 조이스틱을 앞으로 밀면
- **THEN** `/cmd_vel_web`에 양의 linear.x가 발행되고 로봇이 전진한다

### Requirement: Robot Status Monitoring
웹 서버는 로봇 위치(odom), 속도, 연결 상태를 조회하는 API를 제공 SHALL 한다.

#### Scenario: 상태 조회
- **WHEN** 클라이언트가 `GET /api/status`를 요청하면
- **THEN** 최신 x, y, yaw, 선속도, 각속도, 비상정지 상태를 JSON으로 반환한다

### Requirement: Map View and Goal Sending
웹 UI는 현재 지도를 표시하고 클릭한 위치를 Nav2 목표로 전송 SHALL 한다.

#### Scenario: 목표 지정
- **WHEN** Nav2가 실행 중이고 사용자가 지도 위 지점을 클릭하면
- **THEN** 해당 좌표가 `/goal_pose`(map frame)로 발행되고 로봇이 이동을 시작한다

#### Scenario: Nav2 미실행
- **WHEN** Nav2가 실행 중이 아닌 상태에서 목표를 지정하면
- **THEN** API는 오류를 반환하고 UI에 "Nav2 미실행"을 표시한다
