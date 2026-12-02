# Design: 기준선 확인

## Decisions
1. **수정 없이 측정만 한다.** 공식 구성 그대로 동작을 확인하고 값을 기록한다.
2. **모든 첫 시험은 바퀴를 띄운 상태**에서 한다.
3. `cmd_vel` 중단 시험: `ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}}"`로
   1회 발행한 뒤 바퀴가 계속 도는지 관찰한다. 계속 돌면 `stella_safety`의 watchdog은 필수이며,
   로봇 쪽에 반드시 있어야 한다.
4. 자원 측정은 bringup(모터·LiDAR·IMU)만 실행한 상태의 CPU·메모리를 `top`으로 기록한다.

## Risks
- 시험 중 로봇이 폭주할 수 있다 → 거치대 사용, 전원 스위치에 손이 닿는 위치에서 진행
- 로봇 이미지가 ROS1이면 이 change의 나머지가 막힌다 → 0.1을 가장 먼저 확인
