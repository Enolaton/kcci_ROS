# Project Context

## Purpose
STELLA N2(NTREX 교육용 모바일 로봇)는 Ubuntu + ROS2 Foxy 원격 PC를 전제로 설계되어 있다.
이 프로젝트는 이를 **로봇(ODROID) ↔ 서버(라즈베리파이 1번: 웹·중계) ↔ 판단(라즈베리파이 2번)** 구성(PC 브라우저는 서버에 접속, 판단은 로봇과 직접 연결하지 않음)으로 확장해,
로봇이 복도에서 라이다·카메라로 장애물과 사람을 감지해 정지하고 방향을 바꿔 돌아가는 자율 주행 시연을 만들고, Windows 브라우저에서 상태 확인·자동 시작·정지·비상정지를 하게 하는 것을 목표로 한다 (수동 조종 제외, 2026-12-03 구성 변경, 2026-12-10 구조 확정, 기준: `docs/plan.md`, 기획서: `docs/project-brief.md`).

## Architecture
- **As-Is:** 원격 PC(Ubuntu 20.04, ROS2 Foxy) ↔ 이동로봇(ODROID-C4). 공식 구성이며 teleop·SLAM·Nav2·RViz를 원격 PC에서 실행.
- **To-Be:** PC(웹 클라이언트) ↔[규약 C] 서버 파이1(`stella_web`, 중계기) ↔[규약 B] 판단 파이2(주행 판단, 사람 인식). 서버 파이1 ↔[규약 A, rosbridge] 로봇(`stella_bringup` + `stella_camera` + `stella_safety`). 판단은 로봇과 직접 연결하지 않는다. SLAM은 발전 계획(여유가 있을 때 조사).
- 상세: `docs/architecture.md`, 규약: `docs/interfaces.md`, 계획: `docs/plan.md`

### 결정 이력
| 시점 | 결정 | 이유 |
|---|---|---|
| 초기 | A(WSL2 원격 PC) + C(Tailscale + 웹) 조합 검토 | Windows에서 ROS2를 직접 구동하는 방안 비교 |
| 2026-12-03 | Jetson Nano 구성 폐기, **라즈베리파이 2대(웹 서버/카메라, 판단)로 변경**, 목표를 복도 자율 주행으로 확대 | 팀 회의 결과. 파이 2대 수령(12/06) |
| 2026-12-07 | **Windows는 웹 클라이언트, ROS2는 로봇에서만 쓴다** (파이1·파이2는 ROS2·Docker 없음) | Windows 쪽 DDS·WSL2 문제가 사라지고 안전 책임이 로봇에 모인다 |
| 2026-12-10 | **판단(파이2)은 로봇과 직접 연결하지 않고 서버(파이1)를 거친다.** 장치 사이를 규약 A(로봇↔서버, rosbridge)·B(서버↔판단, WebSocket)·C(PC↔서버, HTTP)로 나누고, 작업을 로봇·서버·판단·공통 영역 단위로 맡는다. 이전의 "2단계 파이2↔로봇 직결"은 폐기 | 각 영역 담당이 자기 장치와 옆의 규약만 책임지고, 가짜 상대로 병렬 개발할 수 있다. 비상정지·끊김 정지는 경로와 무관하게 로봇 watchdog이 맡는다 |
| 보류 | WSL2 원격 PC, Windows 데스크톱 앱 | 웹 UI로 충분하면 불필요 |

## Tech Stack
- 이동로봇: ODROID-C4 (Cortex-A55), Ubuntu Mate 20.04, ROS2 Foxy
- 로봇 패키지: `ntrexlab/STELLA_ODROID_C4_ROS2` (`stella_bringup`, `stella_md`, `stella_ahrs`, `ydlidar_ros`)
- 원격 PC 패키지(기준선 확인용, SLAM·Nav2는 후반 선택 과제): `ntrexlab/STELLA_REMOTE_PC_ROS2_N2` (`stella_teleop`, `stella_cartographer`, `stella_navigation2`)
- 판단 파이2: Raspberry Pi 5, Raspberry Pi OS. ROS2·Docker 없음. 서버와 WebSocket(규약 B)으로만 통신
- 서버 파이1: Raspberry Pi 5, Ubuntu 24.04 LTS (ROS2 없음). 웹 서버·중계기, 로봇과는 rosbridge(규약 A, 게이트 12/10). 1단계에는 카메라 모듈 시험에 사용
- 로봇 카메라: 공식 `stella_camera` (`/camera`, 320×240, 10 Hz, 압축 없음). 서버로 보내는 방식 **미정**
- AI HAT: 수령 완료, 활용 방법 논의 필요
- 웹 백엔드: Python (파이1), 구체 프레임워크 **미정**
- 웹 프론트엔드: 정적 HTML/JS
- 원격 접속: 이번 범위 밖 (백로그)
- 기획·진행 관리: OpenSpec + GitHub(브랜치 `main` ← `dev` ← `HSJ`/`JSH`/`CJW`), 일일 보고는 Slack `일일보고` 채널

## Robot Interface (as-is, 저장소 기준)
| 항목 | 값 |
|---|---|
| 속도 명령 | `cmd_vel` (geometry_msgs/Twist) — `stella_md_node` 구독 |
| 오도메트리 | `odom` (nav_msgs/Odometry), TF `odom → base_footprint` |
| IMU | `imu` (sensor_msgs/Imu, frame `imu_link`) |
| 라이다 | `scan`, frame `base_scan` (YDLIDAR, `/dev/YDLIDAR`, 128000bps) |
| 모터 드라이버 | MW-MDC24D50D, `/dev/MW`(ttyS3), 115200bps, 프로토콜 비공개(`jetson_md.a`) |
| 기구 상수 | 바퀴 간 거리 0.18 m, 1회전 0.21038 m, 60000 pulse/rev |

## Project Conventions
### Code Style
- Python: PEP 8, type hints, `ruff` 포맷
- 기존 STELLA 패키지의 노드·토픽 이름은 변경하지 않는다 (호환성 유지)

### Architecture Patterns
- 로봇의 기존 bringup은 수정하지 않고 **추가 노드로 확장**한다.
- **안전 로직(`stella_safety`)은 항상 로봇 안에 둔다.** 파이·Windows·네트워크가 멈춰도 로봇이 선다.
- 웹 서버는 ROS 전체를 노출하지 않고 필요한 기능만 API로 노출한다. 브라우저에는 rosbridge를 노출하지 않는다.
- 판단은 서버가 준 값만 보고 명령을 만든다. 장치 사이 메시지는 `docs/interfaces.md`의 규약 A·B·C에 있는 것만 쓴다.
- 각 영역은 상대 장치를 흉내 내는 **가짜 상대**(가짜 로봇, 가짜 서버)로 먼저 개발한다.

### Testing Strategy
- 바퀴를 띄운 상태(거치대)에서 먼저 시험한 뒤 지면 주행
- 연결 단절 시나리오(브라우저 끊김, 서버·판단 정지, 구간별 링크 차단, Wi-Fi off)를 구간별로 시험
- 짝별 연결(로봇↔서버, 서버↔판단)을 먼저 시험한 뒤 전체를 잇는다

### Git Workflow
- `main` ← `dev` ← 개인 브랜치(`HSJ`/`JSH`/`CJW`), PR로만 병합(`AGENTS.md`, `docs/team.md`). 작업 하나에 커밋 하나, 메시지에 `tasks.md` 번호

## Domain Context
- 파이1·파이2는 ROS2를 쓰지 않아 DDS 탐색 문제는 로봇 안에서만 남는다
- Foxy는 EOL이며, ODROID-C4 버전은 2023-09 이후 지원이 제한된다 (공식 문서)
- 파이1·파이2는 ROS2를 설치하지 않으므로 Foxy 패키지 호환 문제가 없다. 대신 로봇에 rosbridge를 설치할 수 있는지 확인한다 **[추정]**

## Important Constraints
- 로봇은 **Foxy 유지**. 파이1·파이2는 ROS2를 쓰지 않는다 (서버↔로봇은 rosbridge, 12/10 게이트에서 확인)
- ODROID-C4는 연산 여유가 적다 → SLAM·Nav2는 로봇에서 돌리지 않는다
- CPU 추론(사람 인식) 성능이 목표(5 fps, 지연 0.5초)에 못 미치면 모델·해상도 조정과 AI HAT(수령 완료) 활용을 검토한다
- `stella_md_node`는 마지막 속도를 계속 송신하는 구조로 추정된다 → 통신 단절 시 폭주 위험 (0단계에서 실측)
- 웹 서버·rosbridge를 공용 인터넷에 직접 노출하지 않는다 (외부 접속은 이번 범위 밖)

## External Dependencies
- GitBook 매뉴얼: https://idearobot.gitbook.io/stella-n2
- https://github.com/ntrexlab/STELLA_ODROID_C4_ROS2
- https://github.com/ntrexlab/STELLA_REMOTE_PC_ROS2_N2
- Tailscale 계정(tailnet), Slack 커넥터
