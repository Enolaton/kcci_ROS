# hub/

판단(라즈베리파이 2번, 파이2)의 프로그램과 설정입니다. 판단은 로봇과 직접 연결하지 않고 서버(파이1)와만 통신합니다.

- 영역: **판단**
- 예정: 파이2 Python 환경(ROS2·Docker 없음), 라이다 기반 상태 머신, 규약 B 클라이언트(0.1초마다 `cmd`, 끊김 처리, 재접속), 사람 인식(`frame_req` 때만), 자동 시작 설정
- 관련 change: `add-corridor-autonomy`, `add-pi-hub`(파이2 환경·자동 시작)
- 인터페이스: [docs/interfaces.md](../docs/interfaces.md) 규약 B (서버와 주고받는 메시지)
- 담당: 미정 (12/10 영역 담당 확정 후 기입)
