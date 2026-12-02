# Design: 웹 원격 조종·관제

API·토픽 계약은 `docs/interfaces.md`, 안전 로직은 `add-robot-safety`를 따른다.

## Topology
```
[Windows 브라우저] --HTTP/WS--> [Jetson: stella_web] --DDS--> [로봇: stella_safety → stella_md]
```

## Decisions
1. **rosbridge를 쓰지 않는다.** `stella_web`이 필요한 API만 노출한다. 입력 검증과 속도 제한을 서버에서도 수행한다.
2. **조종 채널은 WebSocket 20 Hz.** 연결이 끊기면 서버가 즉시 `/cmd_vel_web`에 0을 발행한다 (로봇 watchdog은 별도의 두 번째 방어선).
3. **로봇 없이 개발한다.** `tools/mock_robot`이 `/odom`, `/scan`, `/imu`를 발행하고 `/cmd_vel_web`을 받아 로그로 남긴다.
4. **지도는 PNG로 변환해 HTTP로 제공한다** (선택 기능, JSON 직송 회피).
5. **관제 화면은 구간별 상태를 표시한다:** Windows↔Jetson, Jetson↔로봇, 센서(`odom`/`scan`/`imu`) 수신.
6. **인증:** 토큰은 환경 변수에서 읽고 저장소에 넣지 않는다.
7. **외부 접속(선택):** Tailscale ACL로 허용 기기를 제한하고 공용 인터넷에 포트를 열지 않는다.

## Risks
- Jetson에서 `rclpy`가 동작하지 않을 수 있다 (Foxy 환경 문제) → `add-jetson-hub` 12/09 게이트 결과에 따라 웹 서버 위치 조정
- 통합 시험 기간이 짧다(12/17~18) → 필수 기능만 시험
