# Design: 웹 원격 조종

## Topology
```
[Browser (Windows/폰)] --HTTPS/WS over Tailscale--> [ODROID-C4]
                                                    ├ stella_web (FastAPI + rclpy)
                                                    │   pub  /cmd_vel_web (Twist)
                                                    │   pub  /goal_pose, /initialpose
                                                    │   sub  /odom, /map(저빈도), /tf
                                                    ├ stella_safety (watchdog/mux)
                                                    │   sub  /cmd_vel_web, /cmd_vel_nav
                                                    │   pub  /cmd_vel  → stella_md_node
                                                    └ stella_bringup (기존)
[WSL2 PC] Nav2 (선택) --DDS(Discovery Server over Tailscale)--> 로봇
```

## Decisions
1. **C-2 방식 채택 (rosbridge 미사용)**: ROS 전체 노출 대신 필요한 API만 공개, 입력 검증·속도 제한을 서버에서 수행.
2. **cmd_vel 경로 분리**: 웹·Nav2는 `/cmd_vel`에 직접 쓰지 않고 `stella_safety`만 `/cmd_vel`을 발행.
   - 우선순위: 비상정지 > 웹 수동 조종 > Nav2
   - 타임아웃 0.5 s 동안 입력 없으면 0 속도 발행
   - 속도 제한: 선속도 ≤ 0.3 m/s, 각속도 ≤ 1.5 rad/s (설정값)
   - Nav2 사용 시 Nav2의 출력을 `/cmd_vel_nav`로 remap
3. **실시간 채널**: 조종 입력은 WebSocket 20 Hz heartbeat 포함; 연결 끊김 즉시 정지.
4. **지도 전송**: `/map`은 변경 시에만 PNG로 변환해 HTTP로 제공 (JSON 직송 회피).
5. **Tailscale**: 로봇·운영 기기만 tailnet 가입, ACL로 `tag:robot` 포트 8000만 허용. 공용 인터넷 포트 개방 금지.
6. **Nav2 위치**: 기본은 WSL2 PC (C4 연산 부족). DDS over Tailscale는 멀티캐스트 불가 → Discovery Server 사용.

## Open Questions
- `stella_md_node`가 `/cmd_vel` 미수신 시 마지막 속도를 유지하는지 실측 필요 (watchdog 설계 근거)
- Foxy용 rosbridge/foxglove_bridge 지원 여부 (C-1 대안 검토 시)
- C4에서 slam_toolbox/Nav2 경량 설정 구동 가능성
