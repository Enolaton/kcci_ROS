# Project Context

## Purpose
STELLA N2(NTREX 교육용 모바일 로봇)는 Ubuntu + ROS2 Foxy 원격 PC를 전제로 설계되어 있다.
이 프로젝트는 **Windows 환경에서 STELLA N2를 조작·모니터링**할 수 있도록 하는 것을 목표로 한다.

- 개발/매핑 단계: Windows PC(WSL2)를 공식 "원격 PC"로 사용해 SLAM·Nav2·RViz를 구동한다.
- 운용 단계: Tailscale 사설망 위의 웹 서버를 통해 어디서나 브라우저로 조종·모니터링한다.

## Architecture Decision (A / B / C)
| 안 | 구성 | 채택 |
|---|---|---|
| A | WSL2(Ubuntu 20.04 + Foxy)를 원격 PC로 사용, DDS 직접 통신 | ✅ 개발·SLAM·Nav2 담당 |
| B | rosbridge + Windows 전용 앱 | ⬜ C-1의 하위 기술로만 사용 가능 |
| C | Tailscale + 로봇 웹 서버(FastAPI + rclpy) | ✅ 운용·원격 조종 담당 |

결론: **A + C 조합**. C 단독으로는 SLAM/Nav2 연산 위치가 해결되지 않으므로 A가 계산을, C가 접근성을 담당한다.

## Tech Stack
- 로봇 SBC: ODROID-C4 (Cortex-A55), Ubuntu Mate 20.04, ROS2 Foxy
- 로봇 패키지: `ntrexlab/STELLA_ODROID_C4_ROS2` (`stella_bringup`, `stella_md`, `stella_ahrs`, `ydlidar_ros`)
- 원격 PC 패키지: `ntrexlab/STELLA_REMOTE_PC_ROS2_N2` (`stella_teleop`, `stella_cartographer`, `stella_navigation2`)
- Windows 11 + WSL2 (`networkingMode=mirrored`), WSLg(RViz 표시)
- 웹 백엔드: Python FastAPI + rclpy (로봇 측), WebSocket
- 웹 프론트엔드: 정적 HTML/JS (빌드 도구 최소화)
- 원격 접속: Tailscale (ACL로 허용 기기 제한)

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
- ROS2 노드 이름/토픽은 기존 STELLA 패키지 이름을 변경하지 않는다 (호환성 유지)

### Architecture Patterns
- 로봇 기존 bringup은 수정하지 않고 **추가 노드/서비스로 확장**한다.
- 웹 서버는 ROS 전체를 노출하지 않고 **필요 기능만 API로 노출**한다.
- 모든 원격 이동 명령은 **watchdog(명령 타임아웃 시 정지)**을 거친다.

### Testing Strategy
- 바퀴를 띄운 상태(거치대)에서 먼저 시험 후 지면 주행
- 연결 단절 시나리오(Wi-Fi off, 브라우저 종료, Tailscale down)를 반드시 시험

### Git Workflow
- `main` + 기능 브랜치, OpenSpec change ID와 브랜치명 일치

## Domain Context
- ROS2 DDS 탐색은 멀티캐스트 기반 → WSL2 NAT, Tailscale 환경에서 그대로 동작하지 않음
- Foxy는 EOL 상태이며, ODROID-C4 버전은 2023-09 이후 지원 제한(공식 문서)

## Important Constraints
- 로봇·원격 PC 모두 **ROS2 Foxy**로 통일 (배포판 혼용 금지)
- ODROID-C4 연산 여유가 적음 → Cartographer/Nav2는 기본적으로 WSL2 PC에서 실행
- `stella_md_node`는 마지막 속도를 계속 송신하는 구조로 추정 → 통신 단절 시 폭주 위험 (실측 확인 필요)
- 웹/rosbridge를 공용 인터넷에 직접 노출하지 않는다 (Tailscale 내부에서만)

## External Dependencies
- GitBook 매뉴얼: https://idearobot.gitbook.io/stella-n2
- https://github.com/ntrexlab/STELLA_ODROID_C4_ROS2
- https://github.com/ntrexlab/STELLA_REMOTE_PC_ROS2_N2
- Tailscale 계정(tailnet)
