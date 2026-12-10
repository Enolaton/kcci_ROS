## ADDED Requirements

### Requirement: Per-Link Connection Status
관제는 구간별 연결 상태를 표시 SHALL 한다.

#### Scenario: 서버↔로봇 끊김
- **WHEN** 서버의 로봇 rosbridge 연결이 끊기거나 `/scan`이 0.5초 동안 들어오지 않으면
- **THEN** `pi1_robot`이 `lost`가 되고, 관제 화면에 "로봇 끊김"이 표시되며 자동 시작이 비활성화된다

#### Scenario: 서버↔판단 끊김
- **WHEN** 판단의 `cmd`가 0.5초 동안 오지 않거나 판단 연결이 끊기면
- **THEN** `pi1_pi2`가 `lost`가 되고, 화면에 "판단 끊김"이 표시되며 자동 모드가 꺼진다

#### Scenario: 센서 토픽 상태
- **WHEN** `/scan`, `/odom` 또는 카메라 수신이 중단되면
- **THEN** 해당 센서가 비정상으로 표시된다

### Requirement: Anomaly Alerts
관제는 이상 상황을 기록하고 알림 SHALL 한다.

#### Scenario: 비상정지·연결 끊김
- **WHEN** 비상정지가 발동되거나 연결이 일정 시간 끊기면
- **THEN** 로그에 시각과 원인이 남고 화면에 알림이 표시된다
