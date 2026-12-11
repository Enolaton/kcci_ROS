# 시스템 구성 (Architecture)

> 표기: **[사실]** 공식 문서·저장소에서 확인 / **[추정]** 실측 전 / **[미정]** 값 미정 / **[가정]** 이 문서의 전제
> 기준 문서는 [plan.md](plan.md)다. 2026-12-10 회의에서 **판단(파이2)은 로봇과 직접 연결하지 않고, 모든 값과 명령이 서버(파이1)를 거치는 구조**로 확정했다(장치 4개, 규약 3개). 이전의 "2단계: 로봇 ↔ 파이2 직결" 구성은 없앴다. 기획 배경은 [project-brief.md](project-brief.md)에 있다.

## 1. 현재(As-Is)와 목표(To-Be)

| | As-Is (현재) | To-Be (목표) |
|---|---|---|
| 구성 | 원격 PC(Ubuntu) ↔ 이동로봇(ODROID) | **로봇(ODROID) ↔ 서버(파이1) ↔ 판단(파이2)**, PC(브라우저)는 서버에 접속 |
| 사용자 접점 | Ubuntu PC의 teleop·RViz | Windows 브라우저(상태, 자동 시작·정지, 비상정지) |
| 주행 판단 | 사람이 teleop | 판단(파이2)의 라이다 기반 상태 머신(정지 → 회전 → 재전진) |
| 사람 인식 | 없음 | 로봇 카메라(`stella_camera`) 영상 + 판단(파이2) CPU 추론. AI HAT(수령 완료) 활용 방법은 논의 중 |
| 로봇 쪽 | 공식 `stella_bringup` | 공식 bringup + `stella_safety`(신규) + rosbridge |

수동 조종은 이번 범위에서 제외했고, 지도 작성(SLAM) 조사는 여유가 있을 때 하는 발전 계획이다.
Ubuntu 원격 PC는 기준선(baseline) 확인과 개발 보조용으로 남긴다 **[제안, 미결정]**.

### As-Is
```mermaid
flowchart LR
  UPC["원격 PC (Ubuntu 20.04, ROS2 Foxy)<br/>teleop · Cartographer · Nav2 · RViz"]
  ROBOT["이동로봇 (ODROID-C4)<br/>stella_bringup"]
  UPC <-- "DDS (LAN)" --> ROBOT
```

### To-Be (최종 구조, 2026-12-10 확정)
```mermaid
flowchart LR
  subgraph PC["PC (Windows)"]
    UI["브라우저 / 관제 화면"]
  end

  subgraph P1["서버: 파이1 (Raspberry Pi 5, Ubuntu 24.04 LTS)"]
    WEB["stella_web<br/>웹 화면 · API · 토큰 인증"]
    RELAY["중계기<br/>로봇 ↔ 판단 값·명령 전달<br/>구간별 끊김 감지"]
  end

  subgraph P2["판단: 파이2 (Raspberry Pi 5, Raspberry Pi OS)"]
    AUTO["주행 판단<br/>상태 머신 (cmd 0.1초마다)"]
    VIS["사람 인식<br/>CPU 추론 (frame_req 때만)"]
  end

  subgraph ROB["로봇 (ODROID-C4, ROS2 Foxy)"]
    RB["rosbridge<br/>(파이1만 접속 허용)"]
    SAFE["stella_safety (신규)<br/>mux · watchdog · estop · 속도 제한"]
    BRING["stella_bringup · stella_camera<br/>stella_md · ydlidar · stella_ahrs"]
  end

  UI <-- "규약 C · HTTP" --> WEB
  WEB --- RELAY
  RELAY <-- "규약 A · rosbridge" --> RB
  RELAY <-- "규약 B · WebSocket" --> AUTO
  AUTO --- VIS
  RB -- "/cmd_vel_auto · /estop" --> SAFE
  SAFE -- "/cmd_vel" --> BRING
  BRING -- "/scan · /odom · /camera" --> RB
```

한 번의 판단은 이렇게 흐른다: 로봇이 라이다 값을 보낸다 → 서버가 판단에 넘긴다 → 판단이 속도 명령을 만든다 → 서버가 로봇에 넘긴다 → 로봇의 안전 노드가 확인한 뒤 바퀴를 돌린다. 이 순환이 0.1초 주기로 반복된다 **[초안]**. 명령이 장치를 두 번 건너므로 지연이 늘 수 있고, 그래서 비상정지와 끊김 정지는 **경로와 관계없이 로봇의 watchdog이 맡는다**.

핵심 원칙
- **판단은 로봇과 직접 연결하지 않는다.** 모든 값과 명령은 서버를 거친다. 장치 사이는 규약 A·B·C로 나뉘고, 각 영역 담당은 자기 장치와 그 옆의 규약만 책임진다([interfaces.md](interfaces.md)).
- **Windows는 ROS 노드가 아니라 웹 클라이언트**다. WSL2, DDS 멀티캐스트, Windows 방화벽 같은 ROS 네트워크 문제가 Windows 쪽에서 사라진다.
- **안전 로직은 로봇(ODROID)에 둔다.** 서버·판단·PC가 멈추거나 네트워크가 끊겨도 로봇이 스스로 선다.
- **ROS2는 로봇(Foxy)에서만 쓴다.** 파이1(Ubuntu 24.04)·파이2(Pi OS)에는 ROS2와 Docker를 두지 않고 일반 Python 프로그램으로 만든다(2026-12-07 결정). 서버 ↔ 로봇은 로봇의 rosbridge(WebSocket)로 연결한다 **[추정, 12/10 게이트 시험]**.

### 진행 단계
1단계(12/07~12/09)에는 로봇 없이 카메라 모듈 → 파이1 → 파이2 영상 전송을 시험했다. 그 뒤로는 단계별로 구성을 바꾸지 않고, **최종 구조를 처음부터 쓰면서** 각 영역을 가짜 상대로 먼저 만든 뒤 두 장치씩 잇는다. 일정은 [roadmap.md](roadmap.md)에 있다.

```mermaid
flowchart LR
  A["12/10<br/>규약·담당 확정<br/>rosbridge 시험"] --> B["12/11~14<br/>영역별 개발<br/>가짜 상대로"]
  B --> C["12/15~16<br/>짝별 연결<br/>로봇↔서버, 서버↔판단<br/>거치대 시험"]
  C --> D["12/17~22<br/>전체 연결<br/>지면·반복 시험"]
```

## 2. 구성 요소와 책임

| 영역 | 장치 | 구성 요소 | 책임 | 상태 |
|---|---|---|---|---|
| 서버 | PC | 웹 UI (브라우저) | 상태·구간별 연결·정지 이유 표시, 자동 시작·정지, 비상정지 | 신규 |
| 서버 | 파이1 | `stella_web` | 웹 API(규약 C), 토큰 인증, 브라우저 끊김 판정 | 신규 |
| 서버 | 파이1 | 중계기 | 로봇 rosbridge 접속(규약 A), 판단에 `sensor`·`frame` 전달과 `cmd` 수신(규약 B), 구간별 끊김 감지·재연결 | 신규 |
| 판단 | 파이2 | 주행 판단 | 라이다 기반 상태 머신(전진 · 정지 · 회전), 정지 이유·거리 산출, 규약 B 클라이언트 | 신규 |
| 판단 | 파이2 | 사람 인식 | 장애물이 가까울 때만 영상 분석(`frame_req`), 사람 검출 (CPU 추론) | 신규 |
| 로봇 | 로봇 | rosbridge (`rosbridge_suite`, WebSocket) | 로봇 토픽·서비스를 서버(파이1)에만 노출 | 신규, Foxy 설치 가능 여부 시험 **[추정]** |
| 로봇 | 로봇 | `stella_bringup` (`stella_md`, `ydlidar_ros`, `stella_ahrs`), `stella_camera` | 구동·센서·카메라 발행 | 기존, **수정하지 않음** |
| 로봇 | 로봇 | `stella_safety` | `/cmd_vel` 유일 발행자, watchdog, 비상정지, 속도 제한, `/safety_state`, 근접 정지(결정 필요) | 신규 |

1단계에 파이1에 달았던 라즈베리파이용 카메라 모듈은 시험용이다. 이후 영상은 로봇 카메라(`stella_camera`)에서 서버를 거쳐 판단으로 간다.

## 3. 안전 계층

```
PC     → [브라우저 끊김] → 서버 stella_web: 자동 모드 끔 (판단에 enable off)
판단   → [cmd 끊김]     → 서버: 로봇에 0 전달, 자동 모드 끔
서버·판단 → [명령 끊김 / 장치 정지 / 링크 차단] → 로봇 stella_safety: 0.5초 타임아웃 정지
```

- 앞의 두 겹은 **조작 입력이나 판단이 끊긴 것**을 잡고, 마지막 겹은 **서버·판단 자체가 죽은 경우**를 잡는다. 마지막 겹이 로봇 안에 있어야 한다.
- 비상정지는 판단을 거치지 않고 서버가 로봇에 바로 보낸다(규약 A `/estop`).
- 우선순위: 비상정지 > 자동 주행(`/cmd_vel_auto`). 속도 상한(`max_linear` 0.2 m/s 제안 **[초안]**, `max_angular` 1.5 rad/s)은 로봇에서 마지막으로 자른다.
- 카메라(사람 인식)는 "사람/사물 구분"과 표시용이다. **정지 판단의 근거는 라이다와 로봇 watchdog**이며, 카메라 지연이 정지 거리에 영향을 주지 않도록 설계한다.
- **[추정]** `stella_md_node`는 `/cmd_vel`이 끊겨도 마지막 속도를 계속 보내는 구조로 보인다. 실측 전에는 위험하다고 가정하고, 첫 시험은 바퀴를 띄운 상태에서 한다.

## 4. 네트워크

```
[PC(Windows)] ──┐
                ├── [공유기] ── [파이1: 서버] : <PI1_IP>   [미정]
                │        ├──── [파이2: 판단] : <PI2_IP>   [미정]
                └────────Wi-Fi ── [로봇] : <ROBOT_IP>  (DHCP 예약) [미정]
 PC: <WIN_IP> [미정]
```

- 모든 기기는 같은 서브넷에 있어야 한다. 1단계에서 파이1·파이2가 같은 Wi-Fi에서 서로 SSH 접속되는 것을 확인했다. IP 값은 공개 저장소라 적지 않고 팀 Slack에서 공유한다.
- PC ↔ 서버(파이1): HTTP(규약 C)만 사용한다. 공용 인터넷에 열지 않는다.
- 서버(파이1) ↔ 로봇: **rosbridge(WebSocket, 규약 A)**. 로봇이 WebSocket 서버, 파이1의 중계기가 클라이언트다. rosbridge 포트는 **파이1에서만** 접속되게 제한하고(방화벽), 파이2는 로봇에 직접 붙지 않는다. 위험은 로봇(ODROID)의 부하와 `/scan` JSON 전송 지연이다 **[추정, 12/10 게이트 시험]**.
- 서버(파이1) ↔ 판단(파이2): **WebSocket(규약 B)**. 서버가 기다리고 판단이 접속한다. 포트는 설정 파일에만 둔다.
- 로봇 영상: `stella_camera`의 `/camera`(320×240, 10 Hz, 압축 없음)를 그대로 받을지, 압축해 별도 채널로 보낼지 **[미정]**.
- 로봇 Wi-Fi는 절전 모드를 끄고, 로봇 IP는 DHCP 예약으로 고정한다. 공유기 AP 격리는 꺼져 있어야 한다 **[추정: 확인 필요]**.
- 시간 동기화: 로봇·파이1·파이2를 chrony로 맞춘다. 기준 장치(파이1 제안)와 허용 차이(0.05초 제안)는 **[미정]**.
- 외부 접속(Tailscale)은 이번 범위에서 제외했다. 공용 인터넷에 포트를 열지 않는다.

## 5. 데이터 흐름

| 토픽 / 메시지 / API | 방향 | 규약 | 비고 |
|---|---|---|---|
| `/cmd_vel` | `stella_safety` → `stella_md` | 로봇 내부 | [사실] `stella_md_node`가 구독 (`Twist`) |
| `/scan`, `/odom`, `/safety_state` | 로봇 → 서버 | A | `/scan`·`/odom`은 10 Hz로 줄여 구독 **[초안]** |
| `/cmd_vel_auto`, `/estop` | 서버 → 로봇 | A | 명령은 10 Hz, 정지 중에도 0 |
| 로봇 영상 | 로봇 → 서버 | A | 방식 **[미정]** |
| `sensor`, `enable`, `frame` | 서버 → 판단 | B | `frame`은 판단이 요청할 때마다 최신 1장 (v0.2) |
| `cmd`, `state`, `frame_req` | 판단 → 서버 | B | `cmd`·`state`는 0.1초마다 |
| `GET /api/status`, `POST /api/auto`, `POST /api/estop` | PC ↔ 서버 | C | 자세한 형식은 [interfaces.md](interfaces.md) |

## 6. 영역과 작업 묶음

| 영역 | 장치 | 관련 change | 폴더 |
|---|---|---|---|
| 로봇 | 로봇(ODROID) | `verify-robot-baseline`, `add-robot-safety`, `add-pi-hub`(rosbridge·로봇 영상) | `robot/` |
| 서버 | 파이1 | `add-web-remote-control`, `add-pi-hub`(중계기·재연결) | `web/` |
| 판단 | 파이2 | `add-corridor-autonomy`, `add-pi-hub`(파이2 환경·자동 시작) | `hub/` |
| 공통 | — | `setup-team-workflow`, 각 change의 `[공통]` 작업(규약 확정, 측정, 통합 시험) | `tools/`, `docs/` |

영역별 작업 목록은 각 `tasks.md`의 `[로봇]`·`[서버]`·`[판단]`·`[공통]` 표시와 [contracts-draft.md](contracts-draft.md)의 작업 분류표에 있다.

## 7. 아직 모르는 것 (구성에 영향을 줌)

| 항목 | 영향 | 확인 방법 |
|---|---|---|
| **로봇 rosbridge 설치·성능** (Foxy, `/scan` JSON 부하) | 규약 A 방식(rosbridge / 로봇 쪽 중계 프로그램), ODROID 부하 | 12/10 게이트 시험 |
| **로봇 영상 전송 방식** (그대로 / 압축 / 별도 채널) | 로봇·네트워크 부하, 사람 인식 지연 | 연결 방식 시험과 함께 |
| 명령이 두 번 건너는 지연 | 정지 거리 | 구간별 지연 측정, 로봇 근접 정지 결정 |
| AI HAT 활용 방법 (수령 완료) | 사람 인식 성능 | 논의 필요 (급하지 않음) |
| 로봇 SD카드 이미지가 ROS2용인지 | 아니면 이미지 교체 | 로봇에서 `printenv ROS_DISTRO` |
| 공유기 AP 격리 | 기기 간 접속 가능 여부 | `ping`, WebSocket 접속 시험 |
| `/cmd_vel` 중단 시 로봇 동작 | `stella_safety` 설계 근거 | 기준선 실측 |
| ODROID-C4의 여유 자원 | `stella_safety`·rosbridge 동시 실행 가능 여부 | 기준선 `top`, rosbridge 켠 상태 비교 |
