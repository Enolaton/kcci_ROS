# 시스템 구성 (Architecture)

> 표기: **[사실]** 공식 문서·저장소에서 확인 / **[추정]** 실측 전 / **[미정]** 값 미정 / **[가정]** 이 문서의 전제
> 기준 문서는 [plan.md](plan.md)다. 2026-12-03에 Jetson Nano 구성을 폐기하고 라즈베리파이 2대로 바꿨다 (이 문서는 2026-12-07에 그에 맞춰 고쳤다).

## 1. 현재(As-Is)와 목표(To-Be)

| | As-Is (현재) | To-Be (목표) |
|---|---|---|
| 구성 | 원격 PC(Ubuntu) ↔ 이동로봇(ODROID) | **이동로봇(ODROID) ↔ 파이1(웹 서버·관제) ↔ 파이2(판단)**, PC(브라우저)는 파이1에 접속 |
| 사용자 접점 | Ubuntu PC의 teleop·RViz | Windows 브라우저(상태, 자동 시작·정지, 비상정지) |
| 주행 판단 | 사람이 teleop | 파이2의 라이다 기반 상태 머신(정지 → 회전 → 재전진) |
| 사람 인식 | 없음 | 카메라 모듈 + 파이2 CPU 추론 (AI HAT은 필요할 때만) |
| 로봇 쪽 | 공식 `stella_bringup` | 공식 bringup + `stella_safety`(신규) |

수동 조종은 이번 범위에서 제외했고, SLAM·Nav2·지도는 12/19 이후 선택 과제다.
Ubuntu 원격 PC는 기준선(baseline) 확인과 개발 보조용으로 남긴다 **[제안, 미결정]**.

### As-Is
```mermaid
flowchart LR
  UPC["원격 PC (Ubuntu 20.04, ROS2 Foxy)<br/>teleop · Cartographer · Nav2 · RViz"]
  ROBOT["이동로봇 (ODROID-C4)<br/>stella_bringup"]
  UPC <-- "DDS (LAN)" --> ROBOT
```

### To-Be (최종, 3단계)
```mermaid
flowchart LR
  subgraph PC["① PC (Windows)"]
    UI["브라우저 / 관제 화면"]
  end

  subgraph P1["② 파이1 (Raspberry Pi 5, Ubuntu 24.04 LTS)"]
    WEB["stella_web<br/>웹 서버 · 관제"]
  end

  subgraph P2["③ 파이2 (Raspberry Pi 5, Raspberry Pi OS)"]
    AUTO["주행 판단<br/>상태 머신 (/cmd_vel_auto)"]
    VIS["사람 인식<br/>CPU 추론"]
  end

  subgraph ROB["④ 이동로봇 (ODROID-C4)"]
    SAFE["stella_safety (신규)<br/>mux · watchdog · estop · 속도 제한"]
    BRING["stella_bringup<br/>stella_md · ydlidar · stella_ahrs"]
    HW["모터 · LiDAR · IMU · 카메라"]
  end

  UI <-- "HTTP / WebSocket" --> WEB
  WEB <-- "[미정] 연결 방식" --> AUTO
  ROB <-- "rosbridge(WebSocket) 후보 [미정]" --> WEB
  AUTO --- VIS
  SAFE -- "/cmd_vel" --> BRING
  BRING --> HW
```

3단계에서는 **로봇의 센서·명령도 웹 서버(파이1)를 거치는 구조**다(2026-12-03 회의 결과). 지연과 파이1 부하가 늘어나므로, 비상정지와 끊김 정지는 **경로와 관계없이 로봇의 watchdog이 맡는다**.

### 단계별 구성
```mermaid
flowchart LR
  subgraph S1["1단계 (12/07~12/09)"]
    C1["카메라 모듈"] --> A1["파이1"] --> B1["파이2"]
  end
  subgraph S2["2단계 (12/10~12/16)"]
    R2["로봇"] <--> B2["파이2"]
  end
  subgraph S3["3단계 (12/17~12/22)"]
    R3["로봇"] <--> W3["파이1<br/>(웹 서버)"] <--> B3["파이2"]
    W3 <--> U3["PC 브라우저"]
  end
```

핵심 변화
- **Windows는 ROS 노드가 아니라 웹 클라이언트**다. WSL2, DDS 멀티캐스트, Windows 방화벽 같은 ROS 네트워크 문제가 Windows 쪽에서 사라진다.
- **안전 로직은 로봇(ODROID)에 둔다.** 파이1·파이2·PC가 멈추거나 네트워크가 끊겨도 로봇이 스스로 선다.
- **ROS2는 로봇(Foxy)에서만 쓴다.** 파이1(Ubuntu 24.04)·파이2(Pi OS)에는 ROS2와 Docker를 두지 않고 일반 프로그램으로 만든다(2026-12-07 결정). 파이2 ↔ 로봇은 로봇의 rosbridge(WebSocket)로 연결한다 **[추정, 12/10 시험]**. 3단계 파이1 ↔ 로봇도 같은 방식이 후보다 (plan.md §11).

## 2. 구성 요소와 책임

| 장치 | 구성 요소 | 책임 | 상태 |
|---|---|---|---|
| PC | 웹 UI (브라우저) | 상태·센서·연결 표시, 자동 시작·정지, 비상정지, 로그 | 신규 (3단계) |
| 파이1 | 카메라 수집 | 카메라 모듈 영상 수집·1차 가공 (압축·축소·검출 분담은 **[미정]**) | 신규 (1~2단계) |
| 파이1 | `stella_web` | 웹 API, 인증, 로봇·파이2 값 중계 | 신규 (3단계) |
| 파이2 | 주행 판단 | 라이다 기반 상태 머신(전진 · 정지 · 회전), 정지 이유·거리 산출 | 신규 |
| 파이2 | 사람 인식 | 영상 수신·사람 검출 (CPU 추론, 이벤트 기반 ~5 fps) | 신규 |
| 로봇 | rosbridge (`rosbridge_suite`, WebSocket) | 로봇 토픽·서비스를 파이2 프로그램에 노출 | 신규, Foxy 설치 가능 여부 시험 **[추정]** |
| 로봇 | `stella_bringup` (`stella_md`, `ydlidar_ros`, `stella_ahrs`) | 구동·센서 발행 | 기존, **수정하지 않음** |
| 로봇 | `stella_safety` | `/cmd_vel` 유일 발행자, watchdog, 비상정지, 속도 제한, 근접 정지(결정 필요) | 신규 |

## 3. 안전 계층

```
PC     → [웹 연결 끊김] → 파이1 stella_web: 자동 모드 중단 + 정지 명령
파이1·파이2 → [ROS 연결 끊김 / 장치 정지] → 로봇 stella_safety: 0.5초 타임아웃 정지
```

- 첫 번째 겹은 **조작 입력이 끊긴 것**을 잡고, 두 번째 겹은 **파이1·파이2 자체가 죽은 경우**를 잡는다. 두 번째 겹이 로봇 안에 있어야 한다.
- 우선순위: 비상정지 > 자동 주행(`/cmd_vel_auto`). 속도 상한(시연은 `max_linear`를 0.3 m/s보다 낮게, 1.5 rad/s)은 로봇에서 적용한다.
- 카메라(사람 인식)는 "사람/사물 구분"과 표시용이다. **정지 판단의 근거는 라이다와 로봇 watchdog**이며, 카메라 지연이 정지 거리에 영향을 주지 않도록 설계한다.
- **[추정]** `stella_md_node`는 `/cmd_vel`이 끊겨도 마지막 속도를 계속 보내는 구조로 보인다. 실측 전에는 위험하다고 가정하고, 첫 시험은 바퀴를 띄운 상태에서 한다.

## 4. 네트워크

```
[PC(Windows)] ──┐
                ├── [공유기] ── [파이1] : <PI1_IP>   [미정]
                │        ├──── [파이2] : <PI2_IP>   [미정]
                └────────Wi-Fi ── [로봇] : <ROBOT_IP>  (DHCP 예약) [미정]
 PC: <WIN_IP> [미정]
```

- 모든 기기는 같은 서브넷에 있어야 한다. 파이가 유선인지 Wi-Fi인지는 **[미정]**이다.
- PC ↔ 파이1: HTTP/WebSocket(예: 8000 포트)만 사용한다.
- 파이2 ↔ 로봇: **rosbridge(WebSocket)**. 로봇이 WebSocket 서버(포트는 시험 때 정함), 파이2의 판단 프로그램이 클라이언트다. 파이1·파이2에 ROS2·Docker가 없으므로 배포판 혼합, Discovery Server, `ROS_DOMAIN_ID` 문제가 없다. 대신 로봇(ODROID)의 부하와 `/scan` JSON 전송 지연이 위험이다 **[추정, 12/10 게이트 시험]**. rosbridge 포트는 파이2·파이1 IP에서만 접속되게 제한한다.
- 파이1 ↔ 파이2: RTSP, WebSocket, ZeroMQ, MQTT 등이 후보다. 1단계 통신 시험 결과로 정한다 **[미정]**. 파이1 ↔ 로봇(3단계)은 로봇 rosbridge 재사용이 후보다 **[미정]**.
- 로봇 Wi-Fi는 절전 모드를 끄고, 로봇 IP는 DHCP 예약으로 고정한다. 공유기 AP 격리는 꺼져 있어야 한다 **[추정: 확인 필요]**.
- 시간 동기화: 지연 측정을 위해 파이2에 chrony 등을 둔다. 인터넷이 없을 수 있으므로 기준 장치를 정해야 한다 **[미정]**.
- 외부 접속(Tailscale)은 이번 범위에서 제외했다(백로그). 공용 인터넷에 포트를 열지 않는다.

## 5. 데이터 흐름

| 토픽 / API | 방향 | 비고 |
|---|---|---|
| `/cmd_vel` | `stella_safety` → `stella_md` | [사실] `stella_md_node`가 구독 (`Twist`) |
| `/cmd_vel_auto` | 파이2 판단 → `stella_safety` | 신규. 자동 주행 명령 |
| `/auto_state` | 파이2 판단 → 파이1 웹 서버 | 신규. 상태(대기·전진·정지·회전)와 정지 이유 |
| `/odom`, `/scan`, `/imu`, TF | 로봇 → 파이2 | [사실] `odom→base_footprint`, `scan` frame `base_scan` |
| 카메라 영상 / 검출 결과 | 1단계: 파이1 → 파이2, 이후 로봇 쪽 → 파이2 | 전송 방식 **[미정]** |
| `GET /api/status`, `POST /api/auto`, `POST /api/estop` | PC ↔ 파이1 | 자세한 형식은 [interfaces.md](interfaces.md) |

## 6. 단계

| 구성 단계 | 기간 | 내용 | change |
|---|---|---|---|
| 0 (기준선) | 시작 전 | 현재 Ubuntu PC ↔ 로봇으로 연결, teleop, `cmd_vel` 중단 시 동작 실측 | `verify-robot-baseline` |
| 1 | 12/07~12/09 | 카메라 → 파이1 → 파이2 통신·영상 가공 분담 시험, 파이 간 전송 방식 선택 | `add-pi-hub` |
| 2 | 12/10~12/16 | 파이1 자리를 로봇으로 교체: 파이2 ↔ 로봇, 안전 노드, 라이다 정지·회전, 사람 인식 연결 | `add-robot-safety`, `add-corridor-autonomy`(신설 예정) |
| 3 | 12/17~12/22 | 파이1을 웹 서버로 전환, 로봇 ↔ 웹 서버 ↔ 판단, 브라우저 화면 | `add-web-remote-control` |
| 후반 | 12/19 이후 | 지도·SLAM·Nav2 (선택) | — |

## 7. 아직 모르는 것 (구성에 영향을 줌)

| 항목 | 영향 | 확인 방법 |
|---|---|---|
| **로봇 rosbridge 설치·성능** (Foxy, `/scan` JSON 부하) | 파이2↔로봇 연결 가능 여부, ODROID 부하 | 2단계 초반 시험 (게이트 12/10) |
| **파이1(Ubuntu 24.04) ↔ 로봇·파이2 연결 방식** | 3단계 구조, 웹 서버 부하·지연 | 1단계 파이 간 통신 시험 |
| 정지 신호 경로 (웹 서버 경유만 / 로봇 직통 병행) | 정지 신뢰도 | 설계 결정 (제안: 직통 병행) |
| 2단계에서 카메라를 로봇에 다는 방법 | 영상 경로 | 12/10 전 결정 |
| CPU 추론 성능 (5 fps, 지연 0.5초) | AI HAT 도입 여부 | 12/11 첫 측정 |
| 로봇 SD카드 이미지가 ROS2용인지 | 아니면 이미지 교체 | 로봇에서 `printenv ROS_DISTRO` |
| 공유기 AP 격리 | 기기 간 접속 가능 여부 | `ping`, WebSocket 접속 시험 |
| `/cmd_vel` 중단 시 로봇 동작 | `stella_safety` 설계 근거 | 0단계 실측 |
| ODROID-C4의 여유 자원 | `stella_safety` 추가 가능 여부 | 0단계 `top` |
