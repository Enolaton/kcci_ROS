## ADDED Requirements

### Requirement: Authenticated Web Access
파이1 웹 서버는 인증된 요청만 처리 SHALL 하며 공용 인터넷에 직접 노출하지 않는다. (외부망 접속은 이번 범위에서 제외)

#### Scenario: 토큰 없는 요청
- **WHEN** 인증 토큰 없이 자동 시작 또는 비상정지 요청이 오면
- **THEN** 요청이 거부(`401`)되고 로봇은 움직이지 않는다
