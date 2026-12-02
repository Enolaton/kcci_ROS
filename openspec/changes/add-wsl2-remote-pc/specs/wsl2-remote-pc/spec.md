## ADDED Requirements

### Requirement: ROS2 Topic Connectivity
WSL2 원격 PC는 로봇(ODROID-C4)과 동일한 ROS2 Foxy 도메인에 참여하여 로봇 토픽을 송수신 SHALL 한다.

#### Scenario: 로봇 토픽 탐색
- **WHEN** 로봇에서 `ros2 launch stella_bringup robot.launch.py`가 실행 중이고 WSL2에서 `ros2 topic list`를 실행하면
- **THEN** `/cmd_vel`, `/odom`, `/scan`, `/imu`, `/tf`가 목록에 나타난다

#### Scenario: 멀티캐스트 불가 망
- **WHEN** 네트워크가 멀티캐스트를 차단하고 Discovery Server fallback이 설정되어 있으면
- **THEN** 동일하게 로봇 토픽이 탐색된다

### Requirement: Teleoperation from Windows
Windows 사용자는 WSL2에서 `stella_teleop teleop_keyboard`로 로봇을 조종할 수 SHALL 있다.

#### Scenario: 키보드 조종
- **WHEN** 사용자가 teleop_keyboard에서 전진 키를 누르면
- **THEN** 로봇이 전진하고 `/odom`의 x 값이 증가한다

### Requirement: SLAM and Navigation on Remote PC
Cartographer, Nav2, RViz는 WSL2 원격 PC에서 실행 SHALL 되며 로봇 SBC에서는 bringup만 실행한다.

#### Scenario: 지도 작성
- **WHEN** WSL2에서 `stella_cartographer cartographer.launch.py`를 실행하고 로봇을 주행하면
- **THEN** RViz에 지도가 생성되고 `map_saver_cli`로 `map.pgm`/`map.yaml`이 저장된다

#### Scenario: 자율 주행
- **WHEN** `stella_navigation2 navigation2.launch.py map:=$HOME/map.yaml` 실행 후 RViz에서 목표를 지정하면
- **THEN** 로봇이 목표 지점까지 이동한다

### Requirement: Wired PC and Wireless Robot Network
PC(이더넷 고정 IP)와 로봇(Wi-Fi)은 같은 서브넷에서 통신 SHALL 하며, 로봇 IP는 재부팅 후에도 변하지 않아야 한다.

#### Scenario: 로봇 재부팅 후 재연결
- **WHEN** 로봇을 재부팅하고 bringup을 다시 실행하면
- **THEN** 로봇이 같은 IP로 접속되고 PC에서 토픽이 다시 탐색된다

#### Scenario: 다중 네트워크 어댑터
- **WHEN** PC에 이더넷 외의 어댑터(Wi-Fi, Hyper-V, Tailscale)가 함께 활성화되어 있어도
- **THEN** DDS는 지정한 이더넷 IP만 사용해 통신한다
