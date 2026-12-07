# Change: 복도 자율 주행 (라이다 정지·회전·재전진, 사람 인식)

## Why
2026-12-03 회의에서 목표를 "원격 조종·관제"에서 **복도 자율 주행 시연**으로 넓혔다 (`docs/plan.md` §1.1).
전방이 비면 저속 전진, 사람·장애물을 감지하면 정지, 여유 공간이 있으면 제자리 회전 후 다시 전진한다.

## What Changes
- 파이2에 주행 판단 프로그램 추가(ROS2 없음, 로봇 토픽은 rosbridge로 사용): 라이다(`/scan`) 기반 상태 머신(`IDLE` / `FORWARD` / `STOP` / `TURN`)
- 출력은 `/cmd_vel_auto`(로봇의 `stella_safety`가 받음), 상태와 정지 이유는 `/auto_state`로 발행
- 자동 모드 시작·정지 서비스 `/auto_enable`
- 사람 인식: 카메라 영상 + CPU 추론, 라이다가 일정 거리 안에서 장애물을 감지했을 때만 분석(이벤트 기반, 5 fps 안팎), 처음에는 녹화 영상으로 시험
- 시험 기록: 정지 거리, 반복 성공 횟수, 촬영→판단 지연 (rosbag2는 저장소에 올리지 않음)

## Impact
- Affected specs: `corridor-autonomy` (신규)
- Affected code: 신규 `hub/` 아래 파이2 판단 노드 (경로는 구현 PR에서 확정)
- Depends on: `add-pi-hub`(파이2↔로봇 rosbridge 연결, 12/10 게이트), `add-robot-safety`(`/cmd_vel_auto` 입력, 비상정지)
- Blocks: `add-web-remote-control`의 상태 표시·자동 시작·정지 통합
- 카메라는 정지의 근거가 아니다. **정지 판단은 라이다와 로봇 watchdog**이 맡고 카메라는 사람/사물 구분과 표시용이다.
- 개발 초기에는 녹화한 `/scan` 또는 가짜 `/scan`으로 PC에서 시작한다.
