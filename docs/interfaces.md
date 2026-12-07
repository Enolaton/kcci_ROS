# 인터페이스 정의 (초안)

세 트랙(로봇·안전 / 파이2 판단 / 파이1 카메라·웹)이 서로 기다리지 않고 병렬로 작업하기 위한 계약이다. **변경은 PR로만** 하고, 변경 시 영향받는 트랙에 알린다.
`[사실]` 저장소에서 확인 / `[초안]` 이 프로젝트에서 새로 정의, 리뷰 필요 / `[미정]` 1단계 시험 후 결정

기준은 [plan.md](plan.md)와 [architecture.md](architecture.md)다. 수동 조종은 범위에서 제외했으므로 `/cmd_vel_web`·`WS /ws/teleop`은 없다.

## 1. 토픽·서비스 (로봇의 ROS2, 파이2는 rosbridge로 접근)
파이1·파이2에는 ROS2가 없다. 아래 이름은 로봇의 ROS2 토픽·서비스이거나(파이2는 rosbridge(WebSocket)로 구독·발행), 파이2·파이1 프로그램이 주고받는 JSON 메시지의 논리 이름이다 **[초안]**. `/auto_state`, `/auto_enable`은 파이2 판단 프로그램 ↔ 파이1 웹 서버 사이의 메시지이며 전달 방식은 §3에서 정한다.

| 토픽 | 타입 | 발행 → 구독 | 비고 |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | `stella_safety` → `stella_md_node` | [사실] 구독 확인. **발행은 `stella_safety`만** |
| `/cmd_vel_auto` | `geometry_msgs/Twist` | 파이2 판단 노드 → `stella_safety` | [초안] 자동 주행 명령. 상태 머신 출력 |
| `/auto_state` | JSON 메시지 | 파이2 판단 프로그램 → 웹 서버 | [초안] 아래 형식 참고 |
| `/auto_enable` | JSON 요청 `{"enable":true}` | 웹 서버 → 파이2 판단 프로그램 | [초안] true 자동 모드 시작, false 정지 |
| `/estop` | `std_srvs/SetBool` | 웹 서버 → `stella_safety` | [초안] `data=true` 발동, `false` 해제 |
| `/safety_state` | `std_msgs/String` (JSON) | `stella_safety` → 웹 서버 | [초안] 상태(정상/타임아웃/비상정지), 현재 출력 속도 |
| `/odom` | `nav_msgs/Odometry` | `stella_md_node` → 전체 | [사실] frame `odom`→`base_footprint` |
| `/scan` | `sensor_msgs/LaserScan` | `ydlidar` → 전체 | [사실] frame `base_scan` |
| `/imu` | `sensor_msgs/Imu` | `stella_ahrs` → 전체 | [사실] frame `imu_link` |

`/auto_state` 형식 [초안]:
```json
{"state":"STOP","reason":"obstacle_front","front_m":0.42,"free_left_m":1.8,"free_right_m":0.6,"person":false,"stamp":0.0}
```
- `state`: `IDLE`(대기) / `FORWARD`(전진) / `STOP`(정지) / `TURN`(제자리 회전)
- `reason`: `none` / `obstacle_front` / `person` / `no_free_space` / `estop` / `link_lost`

`stella_safety` 파라미터 [초안]: `timeout_s=0.5`, `max_linear`(시연은 0.3 m/s보다 낮게, 값은 시험으로 확정), `max_angular=1.5`(rad/s), 우선순위 `estop > auto`. 전방 근접 정지는 포함 여부 **[결정 필요]** (plan.md §11).

## 2. 웹 API (PC ↔ 파이1, HTTP)
모든 요청에 헤더 `Authorization: Bearer <토큰>`이 필요하다. 토큰이 없거나 틀리면 `401`.

| 메서드 · 경로 | 설명 | 요청 / 응답 |
|---|---|---|
| `GET /api/status` | 상태 | `{"auto":{"state":"STOP","reason":"obstacle_front","front_m":0.42,"person":false},"odom":{"x":0,"y":0,"yaw":0,"v":0,"w":0},"safety":"ok","links":{"pc_pi1":"ok","pi1_pi2":"ok","pi2_robot":"ok"},"sensors":{"odom":"ok","scan":"ok","imu":"ok","camera":"ok"}}` |
| `POST /api/auto` | 자동 모드 시작·정지 | `{"enable":true}` → `{"enabled":true}` |
| `POST /api/estop` | 비상정지 | `{"engage":true}` → `{"engaged":true}` |
| `GET /api/log` | 최근 이벤트 로그 (선택) | `[{"t":0.0,"msg":"..."}]` |

규칙
- 자동 모드는 **시작 요청 이후에만** `/cmd_vel_auto`가 나가고, 정지·연결 끊김 시 즉시 멈춘다.
- 웹 연결이 끊기면 서버는 자동 모드를 끄고, 로봇의 `stella_safety`도 0.5초 안에 멈춘다 (두 겹).
- 속도 값은 판단 노드에서 한 번, 로봇에서 한 번 더 상한으로 자른다.
- 파이1 웹 서버가 로봇·파이2와 연결하는 방식(1단계 통신 시험 결과)은 **[미정]**이며, 정해지면 아래 §3에 적는다.

## 3. 파이 간 통신 (미정)
1단계(12/07~12/09) 시험 후 채운다.
| 구간 | 보내는 것 | 후보 방식 | 비고 |
|---|---|---|---|
| 파이1 → 파이2 | 카메라 영상 또는 1차 가공 값 | RTSP / WebSocket / ZeroMQ / 기타 (ROS2 없음) | 지연·손실·CPU 사용률 측정 후 선택 |
| 파이2 ↔ 로봇 (2단계) | `/scan`·`/odom`·`/imu` 구독, `/cmd_vel_auto` 발행 | rosbridge(WebSocket) | 로봇에 `rosbridge_suite` 설치 필요 **[추정, 12/10 시험]** |
| 로봇 ↔ 파이1 (3단계) | `/odom`·`/scan` 요약, `/estop` | rosbridge 재사용 / WebSocket / MQTT | 파이1은 ROS2 없음 **[미정]** |

## 4. 변경 절차
1. 이 문서를 수정하는 PR을 올리고 영향받는 트랙의 팀원을 리뷰어로 지정한다.
2. 승인 후 병합하고, 구현은 병합된 내용을 기준으로 맞춘다.
