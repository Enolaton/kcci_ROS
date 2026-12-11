# tools/

공통 점검 스크립트와 개발 보조 도구입니다.

- 영역: **공통**
- 예정: **가짜 상대** — `mock_robot/` (서버 개발용 가짜 로봇: 녹화한 `/scan`·`/odom`을 rosbridge처럼 발행, 명령 기록), 가짜 서버 (판단 개발용: 녹화한 `/scan`을 규약 B `sensor`로 재생), `check_link.sh` (구간별 연결 점검)
- 관련 change: `add-pi-hub`, `add-web-remote-control`, `add-corridor-autonomy`
- 녹화 파일(rosbag, 영상)은 저장소에 넣지 않습니다.
