# 인터페이스 정의 (초안)

세 트랙이 서로 기다리지 않고 병렬로 작업하기 위한 계약이다. **변경은 PR로만** 하고, 변경 시 영향받는 트랙에 알린다.
`[사실]` 저장소에서 확인 / `[초안]` 이 프로젝트에서 새로 정의, 리뷰 필요

## 1. ROS2 토픽 (Jetson ↔ 로봇, DDS)
| 토픽 | 타입 | 발행 → 구독 | 비고 |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | `stella_safety` → `stella_md_node` | [사실] 구독 확인. **발행은 `stella_safety`만** |
| `/cmd_vel_web` | `geometry_msgs/Twist` | `stella_web` → `stella_safety` | [초안] 수동 조종 |
| `/cmd_vel_nav` | `geometry_msgs/Twist` | Nav2 → `stella_safety` | [초안] Nav2 출력을 remap |
| `/estop` | `std_srvs/SetBool` | `stella_web` → `stella_safety` | [초안] `data=true` 발동, `false` 해제 |
| `/safety_state` | `std_msgs/String` (JSON) | `stella_safety` → `stella_web` | [초안] 상태(정상/타임아웃/비상정지), 현재 출력 속도 |
| `/odom` | `nav_msgs/Odometry` | `stella_md_node` → 전체 | [사실] frame `odom`→`base_footprint` |
| `/scan` | `sensor_msgs/LaserScan` | `ydlidar` → 전체 | [사실] frame `base_scan` |
| `/imu` | `sensor_msgs/Imu` | `stella_ahrs` → 전체 | [사실] frame `imu_link` |

`stella_safety` 파라미터 [초안]: `timeout_s=0.5`, `max_linear=0.3`(m/s), `max_angular=1.5`(rad/s), 우선순위 `estop > web > nav`.

## 2. 웹 API (Windows ↔ Jetson, HTTP/WebSocket)
모든 요청에 헤더 `Authorization: Bearer <토큰>`이 필요하다. 토큰이 없거나 틀리면 `401`.

| 메서드 · 경로 | 설명 | 요청 / 응답 |
|---|---|---|
| `WS /ws/teleop` | 조종 채널 | 요청(20 Hz): `{"seq":1,"linear":0.1,"angular":0.0}` 응답: `{"seq":1,"state":"ok"}` |
| `GET /api/status` | 상태 | `{"odom":{"x":0,"y":0,"yaw":0,"v":0,"w":0},"safety":"ok","links":{"web_jetson":"ok","jetson_robot":"ok"},"sensors":{"odom":"ok","scan":"ok","imu":"ok"}}` |
| `POST /api/estop` | 비상정지 | `{"engage":true}` → `{"engaged":true}` |
| `GET /api/map.png` | 지도 (선택) | PNG |
| `POST /api/goal` | 목표 지정 (선택) | `{"x":1.0,"y":0.5,"yaw":0.0}` |

규칙
- WebSocket이 끊기면 서버는 즉시 `/cmd_vel_web`에 0을 발행하고, 로봇의 `stella_safety`도 0.5초 안에 멈춘다 (두 겹).
- 속도 값은 서버에서 한 번, 로봇에서 한 번 더 상한으로 자른다.

## 3. 변경 절차
1. 이 문서를 수정하는 PR을 올리고 영향받는 트랙의 팀원을 리뷰어로 지정한다.
2. 승인 후 병합하고, 구현은 병합된 내용을 기준으로 맞춘다.
