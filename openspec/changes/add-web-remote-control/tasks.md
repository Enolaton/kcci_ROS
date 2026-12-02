## 1. 사전 검증
- [ ] 1.1 `/cmd_vel` 1회 발행 후 중단 시 로봇 동작 실측 (계속 이동 여부)
- [ ] 1.2 C4 CPU/메모리 여유 측정 (bringup 단독)

## 2. 안전 (최우선)
- [ ] 2.1 `stella_safety` 패키지: mux + watchdog + 속도 제한
- [ ] 2.2 비상정지 서비스 `/estop` (set/clear)
- [ ] 2.3 단위 테스트: 타임아웃, 우선순위, 제한값

## 3. 원격 접속
- [ ] 3.1 로봇·Windows에 Tailscale 설치, MagicDNS 이름 지정 (`stella-n2`)
- [ ] 3.2 ACL 작성 (운영 기기 → `tag:robot:8000`만 허용)

## 4. 웹 서버 `stella_web`
- [ ] 4.1 FastAPI + rclpy 노드 골격, systemd 서비스 등록
- [ ] 4.2 WS `/ws/teleop` (heartbeat, 끊김 시 정지)
- [ ] 4.3 GET `/api/status` (odom, 배터리/연결 상태)
- [ ] 4.4 GET `/api/map.png`, POST `/api/goal`, POST `/api/initialpose`
- [ ] 4.5 POST `/api/estop`

## 5. 프론트엔드
- [ ] 5.1 가상 조이스틱 + 비상정지 버튼 (모바일 대응)
- [ ] 5.2 지도 표시 + 로봇 위치 + 클릭으로 목표 지정

## 6. 통합 시험
- [ ] 6.1 거치대 상태: Wi-Fi off / 탭 닫기 / Tailscale down 시 0.5 s 내 정지
- [ ] 6.2 외부망(LTE)에서 접속·조종
- [ ] 6.3 WSL2 Nav2 + 웹 목표 전송 주행
