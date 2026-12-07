# Project Context

## Purpose
STELLA N2(NTREX 교육용 모바일 로봇)는 Ubuntu + ROS2 Foxy 원격 PC를 전제로 설계되어 있다.
이 프로젝트는 이를 **PC(브라우저) ↔ 라즈베리파이 1번(웹 서버) ↔ 라즈베리파이 2번(판단) ↔ 이동로봇(ODROID)** 4계층으로 확장해,
로봇이 복도에서 라이다·카메라로 장애물과 사람을 감지해 정지하고 방향을 바꿔 돌아가는 자율 주행 시연을 만들고, Windows 브라우저에서 상태 확인·자동 시작·정지·비상정지를 하게 하는 것을 목표로 한다 (수동 조종 제외, 2026-12-03 구성 변경, 기준: `docs/plan.md`).

## Architecture
- **As-Is:** 원격 PC(Ubuntu 20.04, ROS2 Foxy) ↔ 이동로봇(ODROID-C4). 공식 구성이며 teleop·SLAM·Nav2·RViz를 원격 PC에서 실행.
- **To-Be:** PC(웹 클라이언트) ↔ 파이1(`stella_web`, 카메라 수집) ↔ 파이2(주행 판단, 사람 인식) ↔ 로봇(`stella_bringup` + `stella_safety`). SLAM·Nav2는 12/19 이후 선택 과제.
- 상세: `docs/architecture.md`, 계획: `docs/plan.md`

### 결정 이력
| 시점 | 결정 | 이유 |
|---|---|---|
| 초기 | A(WSL2 원격 PC) + C(Tailscale + 웹) 조합 검토 | Windows에서 ROS2를 직접 구동하는 방안 비교 |
| 2026-12-03 | Jetson Nano 구성 폐기, **라즈베리파이 2대(웹 서버/카메라, 판단)로 변경**, 목표를 복도 자율 주행으로 확대 | 팀 회의 결과. 파이 2대 수령(12/06) |
| 현재 | **Windows는 웹 클라이언트, ROS2는 파이2↔로봇 구간에 둔다** (파이1 연결 방식은 1단계 시험 후 결정) | Windows 쪽 DDS·WSL2 문제가 사라지고 안전 책임이 로봇에 모인다 |
| 보류 | WSL2 원격 PC, rosbridge, Windows 데스크톱 앱 | 웹 UI로 충분하면 불필요 |

## Tech Stack
- 이동로봇: ODROID-C4 (Cortex-A55), Ubuntu Mate 20.04, ROS2 Foxy
- 로봇 패키지: `ntrexlab/STELLA_ODROID_C4_ROS2` (`stella_bringup`, `stella_md`, `stella_ahrs`, `ydlidar_ros`)
- 원격 PC 패키지(기준선 확인용, SLAM·Nav2는 후반 선택 과제): `ntrexlab/STELLA_REMOTE_PC_ROS2_N2` (`stella_teleop`, `stella_cartographer`, `stella_navigation2`)
- 파이2: Raspberry Pi 5, Raspberry Pi OS. ROS2 환경 **미정** (Docker 컨테이너: Jazzy 또는 Foxy, 게이트 12/10)
- 파이1: Raspberry Pi 5, Ubuntu 24.04 LTS (Jazzy 설치 가능 **[추정]**). 1~2단계 카메라 수집, 3단계 웹 서버
- 웹 백엔드: Python (파이1), 구체 프레임워크·연결 방식 **미정**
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
- 웹 서버는 ROS 전체를 노출하지 않고 필요한 기능만 API로 노출한다.

### Testing Strategy
- 바퀴를 띄운 상태(거치대)에서 먼저 시험한 뒤 지면 주행
- 연결 단절 시나리오(Windows 끊김, 파이1·파이2 정지, Wi-Fi off)를 구간별로 시험

### Git Workflow
- `main` + 기능 브랜치, PR로 병합. 작업 하나에 커밋 하나, 메시지에 `tasks.md` 번호

## Domain Context
- ROS2 DDS 탐색은 멀티캐스트 기반이라 유선↔무선 구간에서 불안정할 수 있다 → Discovery Server(unicast) 사용
- Foxy는 EOL이며, ODROID-C4 버전은 2023-09 이후 지원이 제한된다 (공식 문서)
- Foxy는 Ubuntu 20.04용 패키지다. 파이2(Raspberry Pi OS)에서는 직접 설치가 안 될 수 있다 **[추정]** → Docker 컨테이너(Jazzy 또는 Foxy)

## Important Constraints
- 로봇은 **Foxy 유지**. 파이2의 배포판은 12/10 게이트에서 확정한다 (혼합 시 DDS 통신 시험 필요)
- ODROID-C4는 연산 여유가 적다 → SLAM·Nav2는 로봇에서 돌리지 않는다
- CPU 추론(사람 인식) 성능은 12/11 첫 측정으로 판정하고, 부족하면 AI HAT 도입을 검토한다
- `stella_md_node`는 마지막 속도를 계속 송신하는 구조로 추정된다 → 통신 단절 시 폭주 위험 (0단계에서 실측)
- 웹 서버·rosbridge를 공용 인터넷에 직접 노출하지 않는다 (외부 접속은 이번 범위 밖)

## External Dependencies
- GitBook 매뉴얼: https://idearobot.gitbook.io/stella-n2
- https://github.com/ntrexlab/STELLA_ODROID_C4_ROS2
- https://github.com/ntrexlab/STELLA_REMOTE_PC_ROS2_N2
- Tailscale 계정(tailnet), Slack 커넥터
