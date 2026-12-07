## ADDED Requirements

### Requirement: ROS2 Runtime on Pi 2
파이2는 로봇과 통신할 수 있는 ROS2 실행 환경을 제공 SHALL 한다. 배포판(Docker 컨테이너: Jazzy 또는 Foxy)은 12/10까지 결정해 기록한다.

#### Scenario: 로봇 토픽 탐색
- **WHEN** 로봇에서 `stella_bringup`이 실행 중이고 파이2에서 `ros2 topic list`를 실행하면
- **THEN** `/cmd_vel`, `/odom`, `/scan`, `/imu`, `/tf`가 목록에 나타난다

#### Scenario: 배포판이 다른 구간
- **WHEN** 파이2 컨테이너가 Jazzy이고 로봇이 Foxy일 때 파이2에서 `/odom`을 구독하면
- **THEN** 값이 실제로 수신되고, 수신되지 않으면 Foxy 컨테이너 또는 중계 방식으로 전환한다는 결정이 기록된다

### Requirement: Unicast Discovery Between Pi 2 and Robot
유선·무선 구간에서 멀티캐스트에 의존하지 않고 파이2와 로봇이 서로를 찾을 수 SHALL 있다.

#### Scenario: Discovery Server 경유 연결
- **WHEN** 로봇이 `ROS_DISCOVERY_SERVER`를 파이2 주소로 설정하고 시작하면
- **THEN** 멀티캐스트가 차단된 네트워크에서도 파이2가 로봇 토픽을 수신한다

#### Scenario: 로봇 재부팅 후 재연결
- **WHEN** 로봇을 재부팅하고 bringup을 다시 실행하면
- **THEN** 같은 IP로 접속되고 파이2에서 토픽이 다시 탐색된다

### Requirement: Pi-to-Pi Link Measurement
파이1 → 파이2 통신은 방식을 고르기 전에 지연·손실·CPU 사용률을 측정 SHALL 한다.

#### Scenario: 전송 방식 선택
- **WHEN** 후보 전송 방식 2종 이상을 같은 조건에서 시험하면
- **THEN** 측정값과 선택 근거가 `docs/interfaces.md`에 기록된다

### Requirement: Baseline Topic Reproduction
파이2는 기준선(`verify-robot-baseline`)에서 확인한 토픽 수신과 명령 전달을 재현 SHALL 한다.

#### Scenario: 명령 전달
- **WHEN** 바퀴를 띄운 상태에서 파이2가 `/cmd_vel`로 낮은 속도의 전진 명령을 보내면
- **THEN** 로봇이 반응하고 `/odom` 값이 변한다

### Requirement: Autostart
파이2 재부팅 후 허브 서비스는 수동 개입 없이 다시 시작 SHALL 된다.

#### Scenario: 재부팅
- **WHEN** 파이2를 재부팅하면
- **THEN** Discovery Server와 필요한 ROS2 환경이 자동으로 시작된다
