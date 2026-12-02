## ADDED Requirements

### Requirement: Authenticated Web Access
Jetson 웹 서버는 인증된 요청만 처리 SHALL 하며 공용 인터넷에 직접 노출하지 않는다.

#### Scenario: 토큰 없는 요청
- **WHEN** 인증 토큰 없이 조종 또는 목표 전송 요청이 오면
- **THEN** 요청이 거부되고 로봇은 움직이지 않는다

### Requirement: Private Network Access Only (3단계)
외부 접속은 Tailscale tailnet 안에서만 가능 SHALL 하다.

#### Scenario: 외부망 접속
- **WHEN** tailnet에 가입된 Windows PC가 LTE 환경에서 Jetson의 웹 주소에 접속하면
- **THEN** 웹 UI가 열린다

#### Scenario: 비인가 기기
- **WHEN** tailnet에 가입되지 않았거나 ACL에 없는 기기가 접속을 시도하면
- **THEN** 연결이 거부된다
