# 프로젝트 계획서

## 1. 목적
STELLA N2(ROS2 Foxy, ODROID-C4)를 **Windows PC 환경에서 조종·매핑·자율주행**할 수 있게 하고,
이후 **브라우저(웹)로 어디서나 모니터링·조종**할 수 있게 한다.

## 2. 범위
**포함**
- Windows PC를 원격 PC로 사용 (WSL2 + ROS2 Foxy)
- 로봇 쪽 안전 노드(`stella_safety`)와 웹 서버(`stella_web`)
- 일일 개발 보고 (Slack DM)

**제외 (이번 범위 아님)**
- 로봇 하드웨어·펌웨어 변경, 모터 드라이버 프로토콜 분석 (프로토콜은 비공개 라이브러리 `jetson_md.a` 안에 있음)
- ROS 배포판 업그레이드 (Foxy 유지)
- Windows 네이티브 ROS2 사용
- 공용 인터넷에 직접 노출하는 서비스

## 3. 성공 기준
| 단계 | 기준 |
|---|---|
| 1단계 | WSL2에서 `/odom`, `/scan`을 수신하고, 키보드 조종, 지도 작성(`map.pgm`/`map.yaml` 저장), Nav2 목표 주행이 된다 |
| 2단계 | 브라우저에서 조종·상태 확인이 되고, 연결이 끊기면 0.5초 안에 정지한다 |
| 3단계 | 외부망(LTE)에서 Tailscale로 접속해 조종할 수 있다 |

## 4. 시작 전 체크리스트
**하드웨어·환경**
- [ ] 로봇 배터리 충전, 바퀴를 띄울 거치대 준비
- [ ] 로봇 SD카드 이미지가 ROS2용인지 확인 (아니면 `stella_ubuntu_mate_20.04_odroid_c4_ros2.img`로 교체)
- [ ] 공유기: 로봇 DHCP 예약, AP 격리 꺼짐 확인
- [ ] PC 이더넷 네트워크 프로필이 "개인(Private)"인지 확인
- [ ] PC·로봇 IP 확정 → `docs/architecture.md`의 `<PC_IP>`, `<ROBOT_IP>` 채우기

**소프트웨어·계정**
- [ ] Windows 11에서 WSL2 사용 가능 (가상화 켜짐)
- [ ] Git·GitHub 로그인 (완료), Node.js·OpenSpec CLI (완료)
- [ ] Slack 커넥터 연결 (완료), 08:00 보고 작업 (등록됨, 시험 실행 전)
- [ ] Tailscale 계정 (3단계 전)

## 5. 진행 순서
1. `add-wsl2-remote-pc` 0~3번 작업 (환경 점검 → WSL2 → 네트워크 → 검증)
2. `add-web-remote-control` 1.1 `cmd_vel` 실측 (1단계 중에 같이 확인)
3. `stella_safety` → `stella_web` → 프론트엔드 → 통합 시험
4. Tailscale 연결

일정은 아직 정하지 않았습니다. 전체 기간과 하루 작업 가능 시간을 알려 주면 단계별 기간을 넣겠습니다. **[미정]**

## 6. 위험과 대응
| 위험 | 가능성 | 영향 | 대응 |
|---|---|---|---|
| 명령이 끊겨도 로봇이 계속 움직임 | 중 | **높음** | 거치대에서 먼저 실측, `stella_safety` watchdog을 웹보다 먼저 구현 |
| 유선↔무선에서 DDS 탐색 실패 | 높음 | 중 | Discovery Server(unicast) 기본안, `check_link.sh` 점검 |
| WSL2 mirrored 네트워크 불안정 | 중 | 중 | 방화벽 점검, 안 되면 Discovery Server·Hyper-V 어댑터 조정 |
| Wi-Fi 끊김·지연 | 중 | 중 | 절전 모드 끄기, 5 GHz, watchdog |
| ODROID-C4 연산 부족 | 중 | 중 | SLAM·Nav2는 PC에서 실행 |
| Foxy EOL, 패키지·도구 지원 중단 | 낮음(단기) | 중 | 이미지 보관, 업그레이드는 별도 계획 |
| 로봇 이미지가 ROS1 | 중 | 중 | 시작 전 체크리스트에서 확인 |

## 7. 검증 계획
| 시험 | 조건 | 합격 기준 |
|---|---|---|
| 연결 | 로봇 bringup 후 PC에서 `ros2 topic list` | `/odom` `/scan` `/imu` 확인, `/odom` 주기 확인 |
| 안전 1 | 거치대, `/cmd_vel` 1회 발행 후 중단 | 동작 결과를 기록 (watchdog 설계 근거) |
| 안전 2 | Wi-Fi off / 탭 닫기 / Tailscale 중단 | 0.5초 안에 정지 |
| 안전 3 | 비상정지 | 즉시 정지, 해제 전까지 입력 무시 |
| 주행 | 지면, 낮은 속도 | 매핑·Nav2 목표 주행 성공 |
| 외부망 | LTE 접속 | 웹 UI 접속, 조종 가능 |

모든 첫 시험은 **바퀴를 띄운 상태**에서 하고, 그다음 지면에서 낮은 속도로 합니다.

## 8. 운영 규칙
- 브랜치 `docs/…`, `feat/…`, PR로 `main`에 병합합니다.
- 작업 하나에 커밋 하나, 메시지에 `tasks.md` 번호를 적고 체크 표시를 함께 갱신합니다.
- 설계가 바뀌면 코드뿐 아니라 OpenSpec 문서도 같이 고칩니다.
- **직접 실행해 확인하지 않은 것은 "미검증"으로 표시**합니다.
- 매일 08:00 보고(Slack DM): 어제 완료, 진행률, 미검증, 결정 필요, 오늘 추천 작업.

## 9. 결정이 필요한 것
- [ ] 전체 일정과 하루 작업 가능 시간
- [ ] 로봇을 거치대 없이 둘 수 있는 장소·바닥 환경(매핑할 공간)
- [ ] Nav2를 로봇에서 돌릴지, PC에서 돌릴지 (기본안: PC)
- [ ] 웹 UI에 접속할 기기 (PC만, 폰 포함)

## 10. 보류 항목 (백로그)
- n8n 자동화: 순찰 스케줄, 상태 알림, 지점(waypoint) API. 필요 시 `stella_web`에 API 토큰 인증과 `GET /api/waypoints` 추가. 2단계 이후.
- Foxglove 또는 rosbridge 기반 시각화
- 카메라 모듈 연동
- 로봇 OS·ROS 배포판 업그레이드 (Ubuntu 22.04 + Humble)

## 11. 참고
- 공식 매뉴얼: https://idearobot.gitbook.io/stella-n2
- 로봇 저장소: https://github.com/ntrexlab/STELLA_ODROID_C4_ROS2
- 원격 PC 저장소: https://github.com/ntrexlab/STELLA_REMOTE_PC_ROS2_N2
