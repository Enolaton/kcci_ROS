## ADDED Requirements

### Requirement: ROS2 Foxy Runtime on Jetson
Jetson Nano는 로봇과 같은 ROS2 Foxy 도메인에 참여하는 실행 환경을 제공 SHALL 한다.

#### Scenario: 로봇 토픽 탐색
- **WHEN** 로봇에서 `stella_bringup`이 실행 중이고 Jetson에서 `ros2 topic list`를 실행하면
- **THEN** `/cmd_vel`, `/odom`, `/scan`, `/imu`, `/tf`가 목록에 나타난다

### Requirement: Unicast Discovery Between Jetson and Robot
유선·무선 구간에서 멀티캐스트에 의존하지 않고 Jetson과 로봇이 서로를 찾을 수 SHALL 있다.

#### Scenario: Discovery Server 경유 연결
- **WHEN** 로봇이 `ROS_DISCOVERY_SERVER`를 Jetson 주소로 설정하고 시작하면
- **THEN** 멀티캐스트가 차단된 네트워크에서도 Jetson이 로봇 토픽을 수신한다

#### Scenario: 로봇 재부팅 후 재연결
- **WHEN** 로봇을 재부팅하고 bringup을 다시 실행하면
- **THEN** 같은 IP로 접속되고 Jetson에서 토픽이 다시 탐색된다

### Requirement: Baseline Reproduction
Jetson은 기준선(`verify-robot-baseline`)에서 확인한 기능을 재현 SHALL 한다.

#### Scenario: 키보드 조종
- **WHEN** 바퀴를 띄운 상태에서 Jetson의 `teleop_keyboard`로 전진 명령을 보내면
- **THEN** 로봇이 반응하고 `/odom` 값이 변한다

### Requirement: Resource Measurement and Placement Decision
SLAM·Nav2 실행 시 Jetson의 자원 사용을 측정해 실행 위치를 결정 SHALL 한다.

#### Scenario: 측정 후 판정
- **WHEN** Jetson에서 Cartographer와 Nav2를 실행하며 CPU·메모리·지연을 측정하면
- **THEN** 측정값과 함께 Nav2 실행 위치(Jetson 또는 Ubuntu PC)가 문서에 기록된다

### Requirement: Autostart
Jetson 재부팅 후 허브 서비스는 수동 개입 없이 다시 시작 SHALL 된다.

#### Scenario: 재부팅
- **WHEN** Jetson을 재부팅하면
- **THEN** Discovery Server와 필요한 ROS2 환경이 자동으로 시작된다
