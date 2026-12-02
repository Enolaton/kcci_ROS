# Change: Tailscale + 웹 서버 기반 원격 조종·모니터링

## Why
WSL2 원격 PC(안 A)는 같은 LAN과 ROS 설치가 필요하다. 운용 단계에서는 Windows·폰 등
어떤 기기에서도 브라우저만으로, 외부망에서도 로봇을 조종·모니터링할 수 있어야 한다. (아키텍처 안 C)

## What Changes
- 로봇에 Tailscale 설치, ACL로 접속 기기 제한
- 로봇에 FastAPI + rclpy 웹 서버(`stella_web`) 추가: 조종, 상태, 지도, 목표 전송 API
- 브라우저 UI: 가상 조이스틱, 비상정지, 상태 표시, 지도 + 목표 지정
- **cmd_vel watchdog** 노드 추가: 명령 타임아웃 시 정지 (안전 필수)
- Nav2 실행 위치를 설정으로 선택 (로봇 / Tailscale 경유 WSL2 PC)

## Impact
- Affected specs: `web-remote-control`, `motion-safety`, `remote-access` (신규)
- Affected code: 신규 ROS2 패키지 `stella_web`, `stella_safety` (기존 `stella_md` 무수정)
- Depends on: `add-wsl2-remote-pc` (지도 작성 및 Nav2 원격 실행 시)
