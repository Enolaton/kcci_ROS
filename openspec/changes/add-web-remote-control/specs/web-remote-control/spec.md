## ADDED Requirements

### Requirement: Browser Auto Start and Stop
사용자는 별도 설치 없이 브라우저에서 자동 주행을 시작·정지 SHALL 할 수 있다.

#### Scenario: 자동 시작
- **WHEN** 사용자가 웹 UI에서 자동 시작을 누르면
- **THEN** 웹 서버가 판단에 `enable on:true`를 보내 자동 모드를 켜고, 그 이후에만 0이 아닌 `/cmd_vel_auto`가 나간다

#### Scenario: 연결이 끊긴 상태의 시작 요청
- **WHEN** 로봇 또는 판단이 끊겼거나 비상정지 중에 자동 시작을 요청하면
- **THEN** `409`를 반환하고 자동 모드를 켜지 않는다

#### Scenario: 브라우저 끊김
- **WHEN** 브라우저 요청이 끊김 판정 시간 동안 없으면
- **THEN** 서버가 자동 모드를 끄고 로그를 남긴다

#### Scenario: 정지
- **WHEN** 사용자가 자동 정지를 누르면
- **THEN** 자동 모드가 꺼지고 로봇이 즉시 멈춘다

### Requirement: Robot Status Monitoring
웹 서버는 자동 주행 상태, 정지 이유와 거리, 로봇 위치(odom), 속도, 안전 상태를 조회하는 API를 제공 SHALL 한다.

#### Scenario: 상태 조회
- **WHEN** 클라이언트가 `GET /api/status`를 요청하면
- **THEN** 자동 상태(`state`, `reason`, 전방 거리, 사람 감지 여부), x, y, yaw, 선속도, 각속도, 안전 상태, 구간별 연결(`pc_pi1`, `pi1_robot`, `pi1_pi2`)을 JSON으로 반환한다

### Requirement: Emergency Stop from Web
웹 UI는 비상정지 버튼을 제공하고 요청을 판단을 거치지 않고 로봇 안전 노드로 바로 전달 SHALL 한다.

#### Scenario: 비상정지
- **WHEN** 사용자가 비상정지 버튼을 누르면
- **THEN** 서버가 로봇 `/estop`을 호출한 결과가 반환되고 화면에 비상정지 상태가 표시된다

#### Scenario: 비상정지 응답 없음
- **WHEN** 로봇이 비상정지 요청에 응답하지 않으면
- **THEN** `503`을 반환하고 화면에 "비상정지 확인 안 됨"이 표시된다
