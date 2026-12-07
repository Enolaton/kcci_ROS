## ADDED Requirements

### Requirement: Python Runtime on Pi 2
파이2는 ROS2와 Docker 없이 판단 프로그램을 실행할 수 있는 Python 환경을 제공 SHALL 한다.

#### Scenario: 환경 확인
- **WHEN** 파이2에서 Python 환경을 활성화하고 OpenCV와 WebSocket 라이브러리 예제를 실행하면
- **THEN** 오류 없이 동작한다

### Requirement: Robot Link via rosbridge
파이2는 로봇의 rosbridge(WebSocket)로 로봇 토픽을 구독하고 명령을 발행할 수 SHALL 있다. 연결 방식은 12/10까지 결정해 기록한다.

#### Scenario: 로봇 토픽 수신
- **WHEN** 로봇에서 `stella_bringup`과 rosbridge가 실행 중이고 파이2 프로그램이 접속해 `/odom`을 구독하면
- **THEN** 값이 실제로 수신된다

#### Scenario: 연결 방식 변경
- **WHEN** rosbridge 설치가 안 되거나 지연·부하가 허용 범위를 넘으면
- **THEN** 로봇 쪽 중계 프로그램 등으로 전환한다는 결정이 기록된다

#### Scenario: 접근 제한
- **WHEN** 허용하지 않은 기기가 rosbridge 포트에 접속을 시도하면
- **THEN** 접속이 거부된다

### Requirement: Reconnection After Link Loss
파이2 프로그램은 로봇과의 연결이 끊긴 뒤 자동으로 다시 연결 SHALL 한다.

#### Scenario: 로봇 재부팅 후 재연결
- **WHEN** 로봇을 재부팅하고 bringup과 rosbridge를 다시 실행하면
- **THEN** 같은 IP로 접속되고 파이2에서 토픽이 다시 수신된다

### Requirement: Pi-to-Pi Link Measurement
파이1 → 파이2 통신은 방식을 고르기 전에 지연·손실·CPU 사용률을 측정 SHALL 한다.

#### Scenario: 전송 방식 선택
- **WHEN** 후보 전송 방식 2종 이상을 같은 조건에서 시험하면
- **THEN** 측정값과 선택 근거가 `docs/interfaces.md`에 기록된다

### Requirement: Baseline Topic Reproduction
파이2는 기준선(`verify-robot-baseline`)에서 확인한 토픽 수신과 명령 전달을 재현 SHALL 한다.

#### Scenario: 명령 전달
- **WHEN** 바퀴를 띄운 상태에서 파이2가 `/cmd_vel_auto`로 낮은 속도의 전진 명령을 보내면
- **THEN** 안전 노드를 거쳐 로봇이 반응하고 `/odom` 값이 변한다

### Requirement: Autostart
파이2 재부팅 후 판단·통신 프로그램은 수동 개입 없이 다시 시작 SHALL 된다.

#### Scenario: 재부팅
- **WHEN** 파이2를 재부팅하면
- **THEN** 판단·통신 프로그램이 자동으로 시작된다
