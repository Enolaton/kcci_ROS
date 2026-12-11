## ADDED Requirements

### Requirement: Python Runtime on Pis
서버(파이1)와 판단(파이2)은 ROS2와 Docker 없이 프로그램을 실행할 수 있는 Python 환경을 제공 SHALL 한다.

#### Scenario: 환경 확인
- **WHEN** 파이1 또는 파이2에서 Python 환경을 활성화하고 OpenCV와 WebSocket 라이브러리 예제를 실행하면
- **THEN** 오류 없이 동작한다

### Requirement: Robot Link via Server Only
로봇 토픽은 서버(파이1)만 rosbridge(WebSocket)로 구독하고 명령을 발행 SHALL 하며, 판단(파이2)은 로봇과 직접 통신하지 않는다. 연결 방식은 12/10까지 결정해 기록한다.

#### Scenario: 로봇 토픽 수신
- **WHEN** 로봇에서 `stella_bringup`과 rosbridge가 실행 중이고 서버가 접속해 `/odom`을 구독하면
- **THEN** 값이 실제로 수신된다

#### Scenario: 연결 방식 변경
- **WHEN** rosbridge 설치가 안 되거나 지연·부하가 허용 범위를 넘으면
- **THEN** 로봇 쪽 중계 프로그램으로 전환한다는 결정이 측정값과 함께 기록된다

#### Scenario: 접근 제한
- **WHEN** 파이1이 아닌 기기(파이2 포함)가 rosbridge 포트에 접속을 시도하면
- **THEN** 접속이 거부된다

### Requirement: Server Relay Between Robot and Judge
서버는 로봇 값을 판단에 `sensor`로 전달하고 판단의 `cmd`를 로봇 `/cmd_vel_auto`로 전달 SHALL 한다(규약 A·B).

#### Scenario: 정상 중계
- **WHEN** 로봇과 판단이 모두 서버에 연결되어 있으면
- **THEN** 판단에 `sensor`가 0.1초마다 전달되고, 판단의 `cmd`가 로봇 `/cmd_vel_auto`로 전달된다

#### Scenario: 판단 끊김
- **WHEN** 판단의 `cmd`가 0.5초 동안 오지 않으면
- **THEN** 서버가 로봇에 0 속도를 보내고 자동 모드를 끈다

#### Scenario: 영상 요청
- **WHEN** 판단이 `frame_req on:true`를 보내면
- **THEN** 서버가 보관 중인 최신 로봇 영상 1장을 프레임 ID·촬영 시각 머리말과 함께 JPEG `frame`으로 판단에 보내고, 다음 요청이 오기 전에는 더 보내지 않는다 (서버는 프레임을 쌓지 않는다)

### Requirement: Reconnection After Link Loss
서버와 판단은 연결이 끊긴 뒤 자동으로 다시 연결 SHALL 하고, 서버는 구간별 연결 상태를 알린다.

#### Scenario: 로봇 재부팅 후 재연결
- **WHEN** 로봇을 재부팅하고 bringup과 rosbridge가 다시 실행되면
- **THEN** 서버가 1초마다 재접속을 시도해 다시 연결되고 `pi1_robot` 상태가 `ok`로 돌아온다

#### Scenario: 판단 재시작
- **WHEN** 판단 프로그램이 다시 시작되면
- **THEN** 판단이 서버에 다시 접속하고 `hello`로 버전을 확인한 뒤 `pi1_pi2` 상태가 `ok`로 돌아온다

### Requirement: Link Measurement
구간별 통신은 방식을 정하기 전과 통합 시험 때 지연·손실을 측정 SHALL 한다.

#### Scenario: 1단계 파이 간 전송
- **WHEN** 파이1 → 파이2 후보 전송 방식 2종 이상을 같은 조건에서 시험하면
- **THEN** 측정값과 선택 근거가 `docs/interfaces.md`에 기록된다

#### Scenario: 구간별 지연
- **WHEN** 로봇↔서버, 서버↔판단 구간의 지연·손실을 측정하면
- **THEN** 값이 기록되어 정지 거리 설계와 규약 값 조정에 쓰인다

### Requirement: Baseline Topic Reproduction
서버를 거친 경로는 기준선(`verify-robot-baseline`)에서 확인한 토픽 수신과 명령 전달을 재현 SHALL 한다.

#### Scenario: 명령 전달
- **WHEN** 바퀴를 띄운 상태에서 판단이 서버를 거쳐 낮은 속도의 전진 `cmd`를 보내면
- **THEN** 안전 노드를 거쳐 로봇이 반응하고 `/odom` 값이 변한다

### Requirement: Autostart
파이1·파이2 재부팅 후 서버·판단 프로그램은 수동 개입 없이 다시 시작 SHALL 된다.

#### Scenario: 재부팅
- **WHEN** 파이2를 재부팅하면
- **THEN** 판단 프로그램이 자동으로 시작되어 서버에 접속한다
