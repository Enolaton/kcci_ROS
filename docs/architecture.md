# 시스템 구성 (Architecture)

STELLA N2를 Windows 환경에서 조작·모니터링하기 위한 목표 구조입니다.
결정 근거는 `openspec/project.md`의 A/B/C 비교를 참고하세요.

> 표기: **[사실]** 공식 문서·저장소에서 확인한 것 / **[추정]** 아직 실측하지 않은 것 / **[미정]** 값이 정해지지 않은 것

## 1. 전체 구성도

```mermaid
flowchart LR
  subgraph PC["Windows 11 PC (이더넷, 고정 IP)"]
    WSL["WSL2 Ubuntu 20.04<br/>ROS2 Foxy<br/>Cartographer · Nav2 · RViz(WSLg)"]
    DS["Fast DDS Discovery Server<br/>(필요 시)"]
    BR["브라우저 / 보고 확인"]
  end

  subgraph ROBOT["STELLA N2 (ODROID-C4, Wi-Fi)"]
    BRINGUP["stella_bringup<br/>stella_md · ydlidar · stella_ahrs"]
    SAFE["stella_safety (신규)<br/>mux · watchdog · estop · 속도 제한"]
    WEB["stella_web (신규)<br/>FastAPI + rclpy"]
    HW["모터 드라이버 /dev/MW<br/>LiDAR /dev/YDLIDAR<br/>IMU /dev/AHRS"]
  end

  PHONE["폰 / 외부 PC (선택)"]

  WSL <-- "DDS (LAN, unicast 권장)" --> BRINGUP
  WSL -- "/cmd_vel_nav" --> SAFE
  WEB -- "/cmd_vel_web" --> SAFE
  SAFE -- "/cmd_vel" --> BRINGUP
  BRINGUP --> HW
  BR -- "HTTP/WS (LAN)" --> WEB
  PHONE -. "Tailscale (2단계)" .-> WEB
```

## 2. 구성 요소와 책임

| 구성 요소 | 위치 | 책임 | 상태 |
|---|---|---|---|
| `stella_bringup` (`stella_md`, `ydlidar_ros`, `stella_ahrs`) | 로봇 | 모터·LiDAR·IMU 구동, `odom`/`scan`/`imu` 발행, TF `odom→base_footprint` | 기존, **수정하지 않음** |
| `stella_safety` | 로봇 | `/cmd_vel`의 **유일한 발행자**. 웹·Nav2 입력을 우선순위로 선택, 0.5초 타임아웃 정지, 속도 제한, 비상정지 | 신규 |
| `stella_web` | 로봇 | 조종(WebSocket), 상태·지도·목표 API | 신규 (2단계) |
| Cartographer / Nav2 / RViz | WSL2 PC | 지도 작성, 자율주행, 시각화 | 기존 패키지 사용 |
| Fast DDS Discovery Server | PC | 멀티캐스트가 막힐 때 노드 탐색 | 필요 시 |
| Tailscale | 로봇 + 기기 | 외부망 접속 | 2단계 |

## 3. 네트워크 구성

```
[공유기]
 ├─ 이더넷 ── Windows PC   : <PC_IP>   (고정)          [미정]
 └─ Wi-Fi  ── 로봇(C4)     : <ROBOT_IP> (DHCP 예약 고정) [미정]
```

- PC와 로봇은 **같은 공유기, 같은 서브넷**이어야 합니다.
- 로봇 IP는 공유기에서 **DHCP 예약**으로 고정합니다. SSH와 DDS 설정이 이 IP를 씁니다.
- PC의 고정 IP는 공유기의 자동 할당 범위 밖의 주소를 씁니다.
- 공유기에 **AP 격리(client isolation)가 꺼져 있어야** 합니다. [추정: 확인 필요]
- DDS: 멀티캐스트가 유선↔무선에서 불안정할 수 있어 **PC를 Discovery Server로 두는 unicast**를 기본안으로 합니다.
  - 로봇: `ROS_DISCOVERY_SERVER=<PC_IP>:11811`
  - 양쪽 `ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION=rmw_fastrtps_cpp`를 통일합니다.
- PC에 어댑터가 여러 개(이더넷, Wi-Fi, Hyper-V, Tailscale)면 DDS가 엉뚱한 주소를 알릴 수 있으므로, **이더넷 IP만 사용하도록 제한**합니다.
- 시간 동기화: 인터넷이 없을 수 있으므로 PC를 NTP 기준으로 두는 방안을 준비합니다. 시간이 어긋나면 TF 오류로 Nav2·SLAM이 실패합니다.
- 로봇 Wi-Fi 절전 모드는 끕니다 (`iw dev wlan0 set power_save off`).

## 4. 데이터 흐름

| 토픽 | 방향 | 타입 | 비고 |
|---|---|---|---|
| `/cmd_vel` | `stella_safety` → `stella_md` | `geometry_msgs/Twist` | [사실] `stella_md_node`가 구독 |
| `/cmd_vel_web` | `stella_web` → `stella_safety` | `Twist` | 신규, 수동 조종 |
| `/cmd_vel_nav` | Nav2 → `stella_safety` | `Twist` | Nav2 출력 remap 필요 |
| `/odom` | `stella_md` → PC·웹 | `nav_msgs/Odometry` | [사실] |
| `/scan` | `ydlidar` → PC | `sensor_msgs/LaserScan` | [사실] frame `base_scan` |
| `/imu` | `stella_ahrs` → PC | `sensor_msgs/Imu` | [사실] |
| `/map` | Cartographer → 웹 | `OccupancyGrid` | 웹에는 PNG로 변환해 제공 |
| `/goal_pose` | 웹 → Nav2 | `PoseStamped` | 진행 상황은 `/odom`·TF로 확인 |

## 5. 안전 계층

```
웹/Nav2 입력 → [속도 제한] → [우선순위: estop > 웹 수동 > Nav2] → [0.5s 타임아웃] → /cmd_vel
```

- 안전 로직은 **반드시 로봇 안의 ROS 노드**에 둡니다. PC·브라우저·n8n 등 외부 요소가 멈추거나 네트워크가 끊겨도 로봇이 서야 합니다.
- [추정] `stella_md_node`는 `/cmd_vel`이 끊겨도 마지막 속도를 계속 모터에 보내는 구조로 보입니다 (10 ms 타이머로 `MDC24D_move` 호출). **실측 전에는 위험하다고 가정**합니다. 따라서 첫 시험은 바퀴를 띄운 상태에서 합니다.

## 6. 단계별 구성

| 단계 | 구성 | change |
|---|---|---|
| 1단계 | PC(WSL2)에서 SLAM·Nav2·RViz·teleop | `add-wsl2-remote-pc` |
| 2단계 | 로봇에 `stella_safety` + `stella_web`, 같은 LAN 브라우저 조종 | `add-web-remote-control` (Tailscale 제외) |
| 3단계 | Tailscale로 외부망 접속 | `add-web-remote-control` (원격 접속) |
| 보류 | n8n 자동화(순찰 스케줄, 알림), Foxglove 시각화 | 아직 change 없음 |

## 7. 아직 모르는 것 (구성에 영향을 줌)

| 항목 | 영향 | 확인 방법 |
|---|---|---|
| 로봇 SD카드 이미지가 ROS1용인지 ROS2용인지 | ROS2 이미지가 아니면 이미지 교체부터 필요 | 로봇에서 `ls /opt/ros`, `printenv ROS_DISTRO` |
| 로봇 Wi-Fi 모듈 종류와 5 GHz 지원 | 지연·끊김 | 로봇에서 `iw dev`, `lsusb` |
| 공유기의 AP 격리·멀티캐스트 설정 | DDS 탐색 방식 선택 | PC↔로봇 `ping`, 토픽 탐색 시험 |
| `/cmd_vel` 중단 시 로봇 동작 | `stella_safety` 설계의 근거 | 거치대에서 1회 발행 후 관찰 |
| ODROID-C4의 여유 CPU·메모리 | Nav2를 로봇에서 돌릴 수 있는지 | bringup 상태에서 `top` |
| Foxy용 rosbridge·foxglove_bridge 설치 가능 여부 | 보류 항목 | `apt-cache policy` |
