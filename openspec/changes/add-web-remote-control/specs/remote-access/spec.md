## ADDED Requirements

### Requirement: Private Network Access Only
웹 서버는 Tailscale tailnet 인터페이스에서만 접근 가능 SHALL 하며 공용 인터넷에 포트를 개방하지 않는다.

#### Scenario: 외부망 접속
- **WHEN** tailnet에 가입된 Windows PC가 LTE 환경에서 `http://stella-n2:8000`에 접속하면
- **THEN** 웹 UI가 열린다

#### Scenario: 비인가 기기
- **WHEN** tailnet에 가입되지 않았거나 ACL에 없는 기기가 접속을 시도하면
- **THEN** 연결이 거부된다

### Requirement: DDS over Tailscale
Nav2를 원격 PC에서 실행할 경우, 로봇과 원격 PC는 Fast DDS Discovery Server를 통해 Tailscale 상에서 통신 SHALL 한다.

#### Scenario: 원격 Nav2
- **WHEN** WSL2 PC와 로봇이 모두 `ROS_DISCOVERY_SERVER`를 PC의 Tailscale IP로 설정하면
- **THEN** PC에서 `/odom`, `/scan`을 수신하고 Nav2 출력이 로봇에 전달된다
