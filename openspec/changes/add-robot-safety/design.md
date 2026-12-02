# Design: stella_safety

토픽 이름·타입·파라미터는 `docs/interfaces.md`가 기준이다.

## Decisions
1. **유일한 발행자:** `/cmd_vel`은 `stella_safety`만 발행한다. 웹은 `/cmd_vel_web`, Nav2는 `/cmd_vel_nav`로 보낸다.
2. **우선순위:** 비상정지 > 웹 수동 > Nav2. 높은 우선순위 입력이 살아 있는 동안 낮은 입력은 무시한다.
3. **타임아웃:** 선택된 입력이 `timeout_s`(기본 0.5초) 동안 오지 않으면 0 속도를 발행한다. 0 속도는 계속 발행해 `stella_md_node`가 마지막 속도를 유지하지 못하게 한다.
4. **속도 제한:** `max_linear`(0.3 m/s), `max_angular`(1.5 rad/s)로 자른다. 웹 서버에서도 한 번 자르지만 로봇이 최종 방어선이다.
5. **비상정지:** `/estop`(SetBool) 서비스. 발동 중에는 모든 입력을 무시하고 0을 발행, 해제는 명시적으로만 가능하다.
6. **상태 발행:** `/safety_state`로 정상/타임아웃/비상정지와 출력 속도를 알린다.
7. **시작 시 상태:** 부팅 직후에는 입력이 올 때까지 0을 발행한다 (자동으로 움직이지 않음).

## Risks
- ODROID-C4 자원이 부족하면 타이머 주기가 흔들릴 수 있다 → 20 Hz 이하로 단순하게 구현, `verify-robot-baseline` 2.2 값으로 확인
- `stella_md_node`가 0 속도를 받아도 관성·제어 지연이 있을 수 있다 → 거치대에서 정지 시간 측정

## Open Questions
- `/cmd_vel` 중단 시 로봇 동작 (`verify-robot-baseline` 2.1 결과로 확정)
