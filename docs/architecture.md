# 시스템 구성 (Architecture)

> 표기: **[사실]** 공식 문서·저장소에서 확인 / **[추정]** 실측 전 / **[미정]** 값 미정 / **[가정]** 이 문서의 전제

## 1. 현재(As-Is)와 목표(To-Be)

| | As-Is (현재) | To-Be (목표) |
|---|---|---|
| 구성 | 원격 PC(Ubuntu) ↔ 이동로봇(ODROID) | **Windows(원격 제어) ↔ Jetson Nano(웹 서버·관제) ↔ 이동로봇(ODROID)** |
| 사용자 접점 | Ubuntu PC의 teleop·RViz | Windows 브라우저(웹 UI) |
| SLAM·Nav2 실행 | 원격 PC | Jetson Nano **[가정]** |
| 웹 서버 | 없음 | Jetson Nano |
| 로봇 쪽 | 공식 `stella_bringup` | 공식 bringup + `stella_safety`(신규) |

**[가정]** Jetson Nano가 현재 Ubuntu 원격 PC의 역할(SLAM·Nav2·ROS2 노드 실행)을 이어받는다.
Ubuntu PC는 전환 기간의 기준선(baseline) 확인용으로 남긴다.

### As-Is
```mermaid
flowchart LR
  UPC["원격 PC (Ubuntu 20.04, ROS2 Foxy)<br/>teleop · Cartographer · Nav2 · RViz"]
  ROBOT["이동로봇 (ODROID-C4)<br/>stella_bringup"]
  UPC <-- "DDS (LAN)" --> ROBOT
```

### To-Be
```mermaid
flowchart LR
  subgraph WIN["① Windows (원격 제어)"]
    UI["브라우저 / 관제 화면"]
  end

  subgraph JET["② Jetson Nano (웹 서버 · 관제)"]
    WEB["stella_web<br/>FastAPI + rclpy"]
    NAV["Cartographer · Nav2<br/>(자원 여유 확인 후)"]
    MON["관제: 상태 · 지도 · 알림 · 로그"]
  end

  subgraph ROB["③ 이동로봇 (ODROID-C4)"]
    SAFE["stella_safety (신규)<br/>mux · watchdog · estop · 속도 제한"]
    BRING["stella_bringup<br/>stella_md · ydlidar · stella_ahrs"]
    HW["모터 · LiDAR · IMU"]
  end

  UI <-- "HTTP / WebSocket" --> WEB
  WEB --- NAV
  WEB --- MON
  JET <-- "ROS2 DDS (unicast)" --> ROB
  SAFE -- "/cmd_vel" --> BRING
  BRING --> HW
```

핵심 변화
- **Windows는 ROS 노드가 아니라 웹 클라이언트**가 된다. 따라서 WSL2, DDS 멀티캐스트, Windows 방화벽 포트 같은 ROS 네트워크 문제가 Windows 쪽에서 사라진다.
- ROS2 통신은 **Jetson ↔ ODROID** 사이에서만 일어난다.
- **안전 로직은 로봇(ODROID)에 둔다.** Jetson이나 Windows가 멈추거나 네트워크가 끊겨도 로봇이 스스로 선다.

## 2. 구성 요소와 책임

| 계층 | 구성 요소 | 책임 | 상태 |
|---|---|---|---|
| ① Windows | 웹 UI (브라우저) | 조종, 지도·위치 표시, 목표 지정, 비상정지, 관제 화면 | 신규 |
| ② Jetson Nano | `stella_web` | 조종(WebSocket)·상태·지도·목표 API, 인증 | 신규 |
| ② Jetson Nano | Cartographer / Nav2 | 지도 작성, 자율주행 (기존 `STELLA_REMOTE_PC_ROS2_N2` 패키지) | 기존 패키지, 이식 |
| ② Jetson Nano | 관제 | 연결 상태, 로봇 상태, 알림, 로그 | 신규 |
| ② Jetson Nano | Fast DDS Discovery Server | 노드 탐색(유선↔무선) | 필요 시 |
| ③ 로봇 | `stella_bringup` (`stella_md`, `ydlidar_ros`, `stella_ahrs`) | 구동·센서 발행 | 기존, **수정하지 않음** |
| ③ 로봇 | `stella_safety` | `/cmd_vel` 유일 발행자, watchdog, 비상정지 | 신규 |

## 3. 안전 계층 (두 겹)

```
Windows → [웹 연결 끊김] → Jetson stella_web: 즉시 정지 명령 + 입력 중단
Jetson  → [ROS 연결 끊김/Jetson 정지] → 로봇 stella_safety: 0.5초 타임아웃 정지
```

- 첫 번째 겹은 **조종 입력이 끊긴 것**을 잡고, 두 번째 겹은 **Jetson 자체가 죽은 경우**를 잡는다. 두 번째 겹이 로봇 안에 있어야 한다.
- 우선순위: 비상정지 > 웹 수동 조종 > Nav2. 속도 상한(기본 0.3 m/s, 1.5 rad/s)은 로봇에서 적용한다.
- **[추정]** `stella_md_node`는 `/cmd_vel`이 끊겨도 마지막 속도를 계속 보내는 구조로 보인다. 실측 전에는 위험하다고 가정하고, 첫 시험은 바퀴를 띄운 상태에서 한다.

## 4. 네트워크

```
[Windows]  ──┐
             ├── [공유기] ── [Jetson Nano]   : <JETSON_IP>  (유선 권장) [미정]
[이더넷 PC] ─┘        └──── Wi-Fi ── [로봇]  : <ROBOT_IP>   (DHCP 예약) [미정]
 Windows: <WIN_IP> (이더넷 고정) [미정]
```

- 세 기기는 같은 서브넷에 있어야 한다. Jetson이 유선인지 Wi-Fi인지는 **[미정]**이다. 유선이면 병목은 로봇 Wi-Fi 구간 하나뿐이다.
- Windows ↔ Jetson: HTTP/WebSocket(예: 8000 포트)만 사용한다.
- Jetson ↔ 로봇: ROS2 DDS. 유선↔무선 구간에서는 멀티캐스트가 불안정할 수 있어 **Jetson을 Discovery Server로 두는 unicast**를 기본안으로 한다 (`ROS_DISCOVERY_SERVER=<JETSON_IP>:11811`). 양쪽 `ROS_DOMAIN_ID`, RMW를 통일한다.
- 로봇 Wi-Fi는 절전 모드를 끄고, 로봇 IP는 DHCP 예약으로 고정한다. 공유기 AP 격리는 꺼져 있어야 한다 **[추정: 확인 필요]**.
- 시간 동기화: 인터넷이 없을 수 있으므로 Jetson을 NTP 기준으로 두는 방안을 준비한다 (TF 시간 오류 방지).
- 외부 접속(3단계): **Jetson에 Tailscale**을 설치한다. 공용 인터넷에 포트를 열지 않는다.

## 5. 데이터 흐름

| 토픽 / API | 방향 | 비고 |
|---|---|---|
| `/cmd_vel` | `stella_safety` → `stella_md` | [사실] `stella_md_node`가 구독 (`Twist`) |
| `/cmd_vel_web`, `/cmd_vel_nav` | `stella_web`·Nav2 → `stella_safety` | 신규. DDS 경유 |
| `/odom`, `/scan`, `/imu`, TF | 로봇 → Jetson | [사실] `odom→base_footprint`, `scan` frame `base_scan` |
| `/map`, `/goal_pose` | Jetson 내부 | Nav2·Cartographer ↔ `stella_web` |
| `WS /ws/teleop` | Windows → Jetson | 20 Hz heartbeat 포함 |
| `GET /api/status`, `/api/map.png`, `POST /api/goal`, `/api/estop` | Windows ↔ Jetson | 지도는 PNG로 변환해 제공 |

## 6. 단계

| 단계 | 내용 | change |
|---|---|---|
| 0 | **기준선 확인**: 현재 Ubuntu PC ↔ 로봇으로 연결, teleop, `cmd_vel` 중단 시 동작 실측 | `verify-robot-baseline` |
| 1 | **Jetson 허브**: Jetson Nano에 ROS2 Foxy 환경을 만들고 0단계 기능 재현, SLAM·Nav2 자원 확인 | `add-jetson-hub` |
| 2 | **안전 + 웹**: 로봇 `stella_safety`, Jetson `stella_web`, Windows 브라우저 조종 | `add-web-remote-control` |
| 3 | **외부 접속**: Jetson에 Tailscale | `add-web-remote-control` |
| 보류 | n8n 자동화, Windows 데스크톱 앱, WSL2 개발 환경 | — |

## 7. 아직 모르는 것 (구성에 영향을 줌)

| 항목 | 영향 | 확인 방법 |
|---|---|---|
| **Jetson Nano의 모델(4GB/2GB)과 OS(JetPack)** | Foxy는 Ubuntu 20.04용 패키지다. Jetson Nano의 기본 OS는 Ubuntu 18.04 계열(JetPack 4.x)로 알려져 있어 **Docker 컨테이너나 별도 이미지가 필요할 수 있음 [추정]** | Jetson에서 `cat /etc/os-release`, `jetson_release` |
| Jetson Nano의 CPU·메모리로 Cartographer·Nav2가 도는지 | Nav2 실행 위치 결정 (Jetson / 기존 Ubuntu PC 유지) | 1단계에서 `top`·`tegrastats`로 측정 |
| 현재 Ubuntu 원격 PC를 앞으로 어떻게 쓸지 | 개발·백업용으로 남길지 | 사용자 결정 |
| Jetson 연결 방식(유선/Wi-Fi) | 지연·끊김 | 사용자 확인 |
| 로봇 SD카드 이미지가 ROS2용인지 | 아니면 이미지 교체 | 로봇에서 `printenv ROS_DISTRO` |
| 공유기 AP 격리·멀티캐스트 | DDS 탐색 방식 | `ping`, 토픽 탐색 시험 |
| `/cmd_vel` 중단 시 로봇 동작 | `stella_safety` 설계 근거 | 0단계 실측 |
| ODROID-C4의 여유 자원 | `stella_safety` 추가 가능 여부 | 0단계 `top` |
