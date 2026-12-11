# web/

서버(라즈베리파이 1번, 파이1)에서 실행되는 웹 서버·중계기와 Windows 브라우저 UI입니다. 1단계(12/07~12/09)에는 파이1을 카메라 모듈 시험에 썼습니다.

- 영역: **서버**
- 예정: 중계기(로봇 rosbridge 접속 ↔ 판단에 `sensor`·`frame` 전달, `cmd` 수신, 구간별 끊김 감지·재연결), `api/` (`stella_web`: 웹 API·토큰 인증·브라우저 끊김 판정), `ui/` (상태·구간별 연결·자동 시작·정지·비상정지 화면; 수동 조종은 범위 밖)
- 관련 change: `add-web-remote-control`, `add-pi-hub`(중계기·재연결)
- 인터페이스: [docs/interfaces.md](../docs/interfaces.md) 규약 A(로봇), B(판단), C(브라우저)
- 담당: 미정 (12/10 영역 담당 확정 후 기입)
