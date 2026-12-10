## 요약
PR #21로 올린 기획서를 기준으로 저장소 문서와 작업 목록을 정리합니다. 문서만 바뀝니다. **영역·작업 ID별 전체 변경 표는 맨 아래 접힌 칸에 있습니다.**

12/10에 확정한 세 가지를 반영했습니다.
1. 판단(파이2)은 로봇과 직접 연결하지 않고, 모든 값과 명령이 서버(파이1)를 거칩니다.
2. 장치 사이는 규약 A·B·C로 나누고, 작업은 로봇·서버·판단·공통 영역 단위로 맡습니다.
3. 진행 방식은 가짜 상대로 영역별 개발 → 짝별 연결 → 전체 연결입니다.

규약의 세부 값(주기, 속도 상한 등)은 `[초안]`·`[결정 필요]`로 남겼습니다.

## 바뀐 것
- `docs/` (plan, architecture, interfaces, roadmap, schedule, team): 2단계 직결 구성을 없애고 서버 경유·영역 기준으로 정리. `interfaces.md`는 규약 A·B·C로 재작성
- README, AGENTS.md, 폴더 README, `openspec/project.md`: 구성 설명과 영역 안내. AGENTS.md에 "규약에 없는 메시지를 만들지 않음" 추가
- `tasks.md` 6개: 모든 작업에 `[로봇]`·`[서버]`·`[판단]`·`[공통]` 표시. 작업 1개 삭제(pi-hub 4.3), 15개 추가, 41개 내용 수정. 작업 수 90 → 104, 완료 수 11 그대로
- `add-pi-hub` 범위를 "장치 연결"(rosbridge, 서버 중계기, 파이 환경)로 변경. 각 change의 proposal·design·spec도 같은 기준으로 수정
- 담당자 이름, `진행(날짜)` 기록, `[x]` 표시는 바꾸지 않았습니다

## 리뷰어가 볼 곳
- **다른 사람 담당 줄이 바뀐 곳**
  - CJW: pi-hub 1.2 (IP 기록 위치를 구성도 → Slack 공유로), 1.4 (USB 대체 문구 삭제)
  - JSH: corridor 2.2 (완료 기준의 "12/11 HAT 판단" → "AI HAT 활용 검토")
- `add-pi-hub`를 "장치 연결"로 바꾼 것과, 새 작업(중계기·가짜 서버 등)을 어느 change에 넣었는지
- 영역 담당과 규약 수치는 12/10 회의 결과로 따로 반영합니다(일부러 비워 둠)

## 관련 작업
- setup-team-workflow 4.1 (문서 재정비), 선행 PR #21
- 기획서 부록의 회의 뒤 할 일: "`tasks.md`를 영역·담당 기준으로 다시 쓰고, plan·architecture·schedule의 2단계 직결 내용 수정"

## 참고
- 파일이 31개로 많지만 같은 구조 변경을 가리키는 문서들이라, 나누면 중간 상태끼리 어긋나서 한 PR로 올립니다.

## 어떻게 확인했나요
- [x] 직접 실행해서 확인함 (방법/결과: `openspec validate --all --strict` 6개 통과, `openspec list`로 작업 수 확인, 문서 안의 작업 ID 참조(`pi-hub 4.7` 같은 형식)가 실제 `tasks.md`에 있는지 스크립트로 대조)
- [x] `openspec validate --all --strict` 통과 (OpenSpec 문서를 바꾼 경우)
- `(추정)` 일정·시간 값은 검증되지 않은 제안값입니다.

## 안전 영향 (로봇이 움직이는 코드·설정인 경우)
- [x] 해당 없음

<details>
<summary><b>전체 변경 표 펼치기</b> (문서별 변경, tasks.md 영역·작업 ID별 변경)</summary>

### 문서별 변경
| 파일 | 바뀐 내용 |
|---|---|
| `docs/plan.md` | 목적·목표·장비(AI HAT 수령, `stella_camera`), §2.1 최종 구조와 영역, 범위(발전 계획 분리), HAT 방침, 완료 기준·목표 시간, 일정(12/10 이후 영역 기준), 위험, 검증(구간별), 결정 목록, 변경 이력 12/10 |
| `docs/architecture.md` | To-Be 구성도를 서버 경유로 다시 그림, 2단계 직결 구성 제거, 구성 요소를 영역별로 정리, 안전 계층·네트워크·데이터 흐름을 규약 A·B·C 기준으로 정리 |
| `docs/interfaces.md` | 규약 A·B·C 구조로 재작성 (`/auto_state`·`/auto_enable` → 규약 B `state`·`enable`, `pi2_robot` 링크 제거). 세부 값과 예시는 `contracts-draft.md`로 링크 |
| `docs/roadmap.md` | 진행 단계 그림, 마일스톤(M2 규약·담당 확정, M3 짝별 연결), 영역별 계획, 게이트(12/10 담당·규약·rosbridge·영상, 12/16 중간 점검) |
| `docs/schedule.md` | 12/10 이후를 날짜 × 영역 표로 재작성 (1단계 사람별 표는 기록으로 유지) |
| `docs/team.md` | 영역 단위 할당 표(담당 미정), 1단계 역할은 "종료"로 유지, 디렉터리 표에 영역 열 추가 |
| `README.md`, `AGENTS.md` | 구성 설명, 문서 목록, 영역 표시 안내, 에이전트 규칙에 "규약에 없는 메시지를 만들지 않음" 추가 |
| `robot/` `web/` `hub/` `tools/` README | 각 폴더의 영역과 규약 |
| `openspec/project.md` | To-Be 구조, 결정 이력 12/10, 기술 스택, Git Workflow 줄 정정 |
| `docs/project-brief.md`, `docs/contracts-draft.md` | 확정된 구조에 붙은 `[클로드 제안]` 표시를 지우고 반영 안내를 추가. 세부 값과 나머지 제안의 표시는 유지 |

### tasks.md 변경 내역
### 없앤 작업
| change | ID | 기존 내용 | 대체 |
|---|---|---|---|
| add-pi-hub | 4.3 | 파이2가 로봇 토픽 직접 구독·`/cmd_vel_auto` 발행 | pi-hub 4.7 서버 중계기 + corridor 3.1 판단 규약 B 클라이언트 |

### 새로 넣은 작업 (모두 담당 `미정`, 단 setup 4.1만 HSJ)
| change | ID | 영역 | 작업 | 예상 | 기한 |
|---|---|---|---|---|---|
| add-pi-hub | 2.3 | 로봇 | 로봇 영상 전송 방식 결정 (서버와 함께) | 1h (추정) | 12/10 |
| add-pi-hub | 3.4 | 공통 | 1단계 실제 완료 내용·측정값 기록 | 1h | 12/10 |
| add-pi-hub | 4.7 | 서버 | 중계기: 로봇 → 판단 `sensor`, 판단 `cmd` → 로봇 | 3h (추정) | 12/11 |
| add-pi-hub | 4.8 | 로봇 | 로봇 카메라(`stella_camera`) 영상 송출 (목표) | 3h (추정) | 12/16 |
| add-pi-hub | 4.9 | 서버 | 로봇 영상 → 판단 `frame` 전달 (목표) | 3h (추정) | 12/18 |
| add-pi-hub | 6.1 | 공통 | 짝별 통합 (로봇↔서버, 서버↔판단) | 3h (추정) | 12/16 |
| add-corridor-autonomy | 1.4 | 판단 | 가짜 서버: 녹화한 `/scan`을 `sensor`로 재생 | 2h (추정) | 12/11 |
| add-corridor-autonomy | 3.6 | 공통 | 시연 장소 준비 | 1h (추정) | 12/15 |
| add-corridor-autonomy | 3.7 | 공통 | 시연 기준 속도 정하기 | 1h (추정) | 미정 |
| setup-team-workflow | 4.1 | 공통 | 문서 재정비 (이 PR) | 3h (추정) | 12/10 |
| setup-team-workflow | 4.2 | 공통 | `contracts/` 스키마·예시 파일 | 2h (추정) | 12/11 |
| setup-team-workflow | 4.3 | 공통 | 병합 일정 통일 (`dev`→`main` 2차 날짜) | 0.5h | 12/11 |
| setup-team-workflow | 4.4~4.6 | 공통 | 진행 공유 방식 개선, 협업 규칙 정리, 학습 목표 정리 | 각 0.5h | 미정 |

`(추정)`은 기획서 부록 작업 분류표의 값이고, 1h·0.5h(추정) 일부는 이번에 잡은 값입니다. 중계기·가짜 서버의 기한은 원래 없었고, `schedule.md`에 맞춰 새로 넣었습니다.

### 내용을 바꾼 작업
| change | ID | 담당 | 영역 | 바뀐 점 |
|---|---|---|---|---|
| add-pi-hub | 1.2 | CJW | 공통 | 완료 기준 "`docs/architecture.md` 값 채움" → "팀 Slack에 공유 (IP는 저장소에 쓰지 않음)". 진행 기록 유지 |
| add-pi-hub | 1.4 | CJW | 서버 | 제목에 "(1단계 시험용)" 추가, 완료 기준의 USB 카메라 대체 문구 삭제 |
| add-pi-hub | 2.2 | 미정 | 로봇 | "파이2 ↔ 로봇" → "로봇 ↔ 서버" 게이트, 선행 4.3 → 4.1, 기록 위치를 규약 A로, 실패 시 +4h 명시 |
| add-pi-hub | 3.2 | HSJ | 공통 | 기록 위치 `interfaces.md` §3 → §5 (문서 재구성) |
| add-pi-hub | 3.3 | HSJ | 공통 | 로봇 시간 맞추기는 baseline 0.5라고 명시 |
| add-pi-hub | 4.1 | 미정 | 로봇 | "파이2에서 접속" → "서버(파이1)에서 접속", 선행에서 2.1 제거 |
| add-pi-hub | 4.2 | 미정 | 로봇 | 접근 허용 "파이2·파이1" → "파이1만" |
| add-pi-hub | 4.4 | 미정 | 서버 | "파이2 재연결" → 서버의 끊김 감지·재연결, 구간별 연결 상태 |
| add-pi-hub | 4.5 | 미정 | 서버 | 점검 대상에 서버↔판단 WebSocket 추가, 선행 4.1 → 4.7 |
| add-pi-hub | 4.6 | 미정 | 공통 | "파이2↔로봇" → 구간별(로봇↔서버, 서버↔판단) |
| add-pi-hub | 5.1 | 미정 | 판단 | 파이2 자동 시작만 남김 (로봇 rosbridge 자동 시작은 safety 3.1로 이동), 1h → 0.5h |
| add-corridor-autonomy | 1.1 | 미정 | 공통 | `/auto_state`·`/auto_enable` 승인 → 규약 B 확정 |
| add-corridor-autonomy | 1.2·1.3 | 미정 | 판단 | 출력이 규약 B `state`·`cmd`, TURN 시간 상한 포함 |
| add-corridor-autonomy | 2.2 | JSH | 판단 | 완료 기준의 "12/11 HAT 판단 입력" → "AI HAT 활용 검토 입력" (HAT 수령 완료). 진행·예정 기록 유지 |
| add-corridor-autonomy | 2.3 | 미정 | 판단 | 이벤트 기반 추론을 `frame_req` 기준으로 |
| add-corridor-autonomy | 2.4 | 미정 | 판단 | "HAT 최종 판정(12/16)" → "AI HAT 활용 방법 검토", 기한 미정 |
| add-corridor-autonomy | 3.1 | 미정 | 판단 | "파이2가 `/scan` 받아 `/cmd_vel_auto` 발행" → 규약 B 클라이언트(10 Hz `cmd`, 끊김 처리, 재접속) |
| add-corridor-autonomy | 3.2~3.5 | 미정 | 공통/판단 | 선행에 짝별 통합·거치대 시험·영상 전달 추가, `/auto_state` → `state` |
| add-corridor-autonomy | 4.1 | 미정 | 공통 | "웹 경유 vs 직결 지연" → 전체 경로 지연 |
| add-robot-safety | 1.1 | 미정 | 공통 | 인터페이스 리뷰 → 규약 A와 안전 파라미터 확정 |
| add-robot-safety | 2.1·2.3 | 미정 | 로봇 | `/safety_state` 형식(규약 A), watchdog의 `mode=timeout` |
| add-robot-safety | 3.1 | 미정 | 로봇 | rosbridge 자동 시작 포함, 선행에 pi-hub 4.1 |
| add-robot-safety | 3.2 | 미정 | 로봇 | "파이2·파이1 정지" → "서버·판단 정지, 서버↔로봇 링크 차단" |
| add-web-remote-control | 1.1 | 미정 | 공통 | 웹 API 명세 → 규약 C 확정 |
| add-web-remote-control | 1.2 | 미정 | 서버 | 가짜 로봇을 rosbridge 흉내(녹화한 `/scan`·`/odom`, 명령 기록)로, 선행 safety 1.1 |
| add-web-remote-control | 2.3~2.5 | 미정 | 서버 | 규약 B `enable`, `409`·`503`, 브라우저 끊김 판정, `/estop` 직통, 구간 이름 |
| add-web-remote-control | 4.1 | 미정 | 서버 | 선행 "pi-hub 3.2" → pi-hub 4.7·corridor 1.1, 중계기 배포 포함 |
| add-web-remote-control | 4.3·4.5 | 미정 | 공통 | 서버·판단 정지 시나리오 구분, "직결 대비 지연" → 구간별 지연 |
| verify-robot-baseline | 0.5 | 미정 | 공통 | "PC와 1초 이내" → 기준 장치(파이1 제안)와 chrony, 허용 차이 0.05초 제안 |
| verify-robot-baseline | 1.2 | 미정 | 로봇 | 12/10 시간이 모자라면 rosbridge 수신 확인으로 대신 가능 |
| verify-robot-baseline | 2.2 | 미정 | 로봇 | rosbridge 켠 상태와 비교할 기준이라고 명시 |
| setup-team-workflow | 1.4 | 미정 | 공통 | "역할(로봇/허브/웹) 확정, 12/04" → "영역(로봇/서버/판단) 담당 확정, 12/10", 선행에서 1.3 제거 |
| setup-team-workflow | 1.5 | 메인 에이전트 | 공통 | 기한 12/10, 반영 대상에 `schedule.md` 영역 열 추가 |

위 표에 없는 작업은 영역 표시만 붙었습니다.

</details>

🤖 Generated with [Claude Code](https://claude.com/claude-code)
