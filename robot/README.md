# robot/

이동로봇(ODROID-C4)에 올라가는 코드입니다.

- 예정: `stella_safety` (ROS2 패키지) — `/cmd_vel` 유일 발행자, watchdog, 비상정지, 속도 제한
- 관련 change: `add-robot-safety`, `verify-robot-baseline`
- 인터페이스: [docs/interfaces.md](../docs/interfaces.md)
- 담당: 미정 (역할 확정 후 기입)

**로봇이 움직이는 코드는 PR에서 작성자가 아닌 1명 이상 승인하고, 거치대 시험 결과를 적습니다.**
