# 프로젝트 계획서

## 1. 목적
STELLA N2 이동로봇을 **Windows에서 원격 제어·관제**할 수 있게 한다.
현재는 원격 PC(Ubuntu) ↔ 로봇 구성이고, 목표는 **Windows ↔ Jetson Nano(웹 서버·관제) ↔ 로봇(ODROID)** 3계층 구성이다.
구성도와 네트워크는 [architecture.md](architecture.md)를 참고한다.

## 2. 범위
**포함**
- 현재 구성(Ubuntu PC ↔ 로봇)의 기준선 확인
- Jetson Nano를 ROS2 허브로 구성 (SLAM·Nav2 실행 가능성 확인 포함)
- 로봇 안전 노드(`stella_safety`)
- Jetson 웹 서버(`stella_web`)와 관제 화면, Windows 브라우저 접속
- 외부망 접속 (Tailscale, Jetson)
- 일일 개발 보고 (Slack DM)

**제외**
- 로봇 하드웨어·펌웨어 변경, 모터 드라이버 프로토콜 분석 (프로토콜은 비공개 라이브러리 `jetson_md.a` 안에 있음)
- ROS 배포판 업그레이드 (Foxy 유지)
- Windows 네이티브 ROS2, Windows 데스크톱 앱 (보류)
- 공용 인터넷에 직접 노출하는 서비스

## 3. 성공 기준
| 단계 | 기준 |
|---|---|
| 0. 기준선 | 현재 Ubuntu PC에서 `/odom`·`/scan` 수신, teleop 주행, `cmd_vel` 중단 시 동작을 기록 |
| 1. Jetson 허브 | Jetson에서 0단계 기능을 재현하고, SLAM·Nav2 구동 가능 여부를 수치(CPU·메모리)로 판정 |
| 2. 안전 + 웹 | Windows 브라우저로 조종·상태 확인, 어느 한 구간이 끊겨도 0.5초 안에 정지 |
| 3. 외부 접속 | 외부망(LTE)에서 Tailscale로 접속해 조종 |

## 4. 시작 전 체크리스트
**하드웨어·환경**
- [ ] 로봇 배터리 충전, 바퀴를 띄울 거치대 준비
- [ ] **Jetson Nano 모델(4GB/2GB), 현재 OS(JetPack) 버전, 저장 장치 확인**
- [ ] Jetson 전원·쿨링, 네트워크 방식(유선/Wi-Fi) 결정
- [ ] 로봇 SD카드 이미지가 ROS2용인지 확인 (아니면 ROS2 IMG로 교체)
- [ ] 공유기: 로봇 DHCP 예약, AP 격리 꺼짐 확인
- [ ] Windows PC·Jetson·로봇 IP 확정 → `architecture.md`의 `<WIN_IP>`, `<JETSON_IP>`, `<ROBOT_IP>` 채우기

**소프트웨어·계정**
- [ ] 현재 Ubuntu 원격 PC가 정상 동작하는지 확인 (기준선)
- [ ] Git·GitHub 로그인 (완료), Node.js·OpenSpec CLI (완료)
- [ ] Slack 커넥터 (완료), 08:00 보고 작업 (등록됨, 시험 실행 전)
- [ ] Tailscale 계정 (3단계 전)

## 5. 진행 순서
1. **0단계** `verify-robot-baseline`: 사전 점검 → 현재 구성으로 연결·teleop → `cmd_vel` 중단 실측
2. **1단계** `add-jetson-hub`: Jetson OS·Foxy 환경 확정 → 로봇과 DDS 연결 → 0단계 기능 재현 → 자원 측정
3. **2단계** `add-robot-safety`(로봇) → `add-web-remote-control`(Jetson 웹 서버, Windows 화면) → 통합 시험
4. **3단계**: Jetson에 Tailscale

기간은 **2026-12-02 ~ 12-23**이다. 마일스톤·주간 계획은 [roadmap.md](roadmap.md), 팀 운영 규칙은 [team.md](team.md)를 따른다.

## 6. 위험과 대응
| 위험 | 가능성 | 영향 | 대응 |
|---|---|---|---|
| 명령이 끊겨도 로봇이 계속 움직임 | 중 | **높음** | 0단계에서 거치대 실측, `stella_safety`를 웹보다 먼저 구현 |
| **Jetson Nano가 Foxy(Ubuntu 20.04)를 지원하지 않음** | **높음 [추정]** | **높음** | Docker 컨테이너 또는 별도 OS 이미지 검토. 안 되면 Ubuntu PC를 Nav2 담당으로 유지 |
| Jetson Nano 자원 부족 (SLAM·Nav2) | 중 | 중 | 1단계에서 측정, 부족하면 Nav2는 Ubuntu PC에 두고 Jetson은 웹·관제만 담당 |
| 유선↔무선 DDS 탐색 실패 | 높음 | 중 | Jetson을 Discovery Server(unicast)로 구성 |
| Wi-Fi 끊김·지연 | 중 | 중 | 절전 모드 끄기, 5 GHz, 로봇 watchdog |
| 구간이 3개로 늘어 장애 지점 증가 | 중 | 중 | 구간별 `check_link.sh`, 관제 화면에 연결 상태 표시 |
| Foxy EOL, 패키지 지원 중단 | 낮음(단기) | 중 | 이미지 보관, 업그레이드는 별도 계획 |
| 로봇 이미지가 ROS1 | 중 | 중 | 체크리스트에서 확인 |

## 7. 검증 계획
| 시험 | 조건 | 합격 기준 |
|---|---|---|
| 기준선 연결 | 현재 Ubuntu PC, 로봇 bringup | `/odom` `/scan` `/imu` 수신 |
| 안전 1 | 거치대, `/cmd_vel` 1회 발행 후 중단 | 동작을 기록 (설계 근거) |
| Jetson 연결 | Jetson ↔ 로봇 DDS | 기준선과 같은 토픽 수신 |
| 자원 | Jetson에서 SLAM·Nav2 실행 | CPU·메모리·지연을 기록, 판정 |
| 안전 2 | Windows 연결 끊김(탭 닫기, 네트워크 차단) | 0.5초 안에 정지 |
| 안전 3 | **Jetson 정지·네트워크 차단** | 로봇이 0.5초 안에 정지 (로봇 watchdog) |
| 안전 4 | 비상정지 | 즉시 정지, 해제 전까지 입력 무시 |
| 주행 | 지면, 낮은 속도 | 매핑·Nav2 목표 주행 성공 |
| 외부망 | LTE 접속 | 웹 UI 접속, 조종 가능 |

모든 첫 시험은 **바퀴를 띄운 상태**에서 하고, 그다음 지면에서 낮은 속도로 한다.

## 8. 운영 규칙
- 브랜치는 `main` ← `dev` ← 개인(`HSJ`, `JSH`, `CJW`), 병합은 PR로만 한다 ([team.md](team.md)).
- 작업 하나에 커밋 하나, 메시지에 `tasks.md` 번호를 적고 체크 표시를 함께 갱신한다.
- 설계가 바뀌면 코드뿐 아니라 OpenSpec 문서도 같이 고친다.
- **직접 실행해 확인하지 않은 것은 "미검증"으로 표시**한다.
- 매일 08:00 보고(Slack DM): 어제 완료, 진행률, PR 변화(있을 때만), 미검증, 결정 필요, 오늘 추천 작업.

## 9. 결정이 필요한 것
- [x] 전체 일정: 12/02 ~ 12/23 (발표 없음)
- [ ] 팀원별 하루 작업 가능 시간 (예상 시간 조정용)
- [ ] 역할 확정(로봇/허브/웹) — 기획 허가와 준비물 정리 후 (12/04 목표)
- [ ] **현재 Ubuntu 원격 PC를 이후에 어떻게 쓸지** (개발·백업용으로 유지 / 역할 종료)
- [ ] Jetson Nano의 연결 방식(유선/Wi-Fi)과 설치 위치(로봇 위 / 고정)
- [ ] Nav2를 어디서 돌릴지 (기본안: Jetson, 자원이 부족하면 Ubuntu PC)
- [ ] 웹 UI에 접속할 기기 (Windows만, 폰 포함)
- [ ] 매핑할 공간과 바닥 환경

## 10. 보류 항목 (백로그)
- n8n 자동화: 순찰 스케줄, 상태 알림. `stella_web`에 API 토큰 인증과 `GET /api/waypoints` 추가. 2단계 이후.
- Windows 데스크톱 앱 (웹 UI로 충분하면 불필요)
- WSL2 개발 환경 (Windows에서 ROS2 도구를 직접 써야 할 때)
- Foxglove 또는 rosbridge 기반 시각화, 카메라 모듈 연동
- 로봇 OS·ROS 배포판 업그레이드 (Ubuntu 22.04 + Humble)

## 11. 참고
- 공식 매뉴얼: https://idearobot.gitbook.io/stella-n2
- 로봇 저장소: https://github.com/ntrexlab/STELLA_ODROID_C4_ROS2
- 원격 PC 저장소: https://github.com/ntrexlab/STELLA_REMOTE_PC_ROS2_N2
