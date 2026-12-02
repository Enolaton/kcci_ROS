## 1. WSL2 환경
- [ ] 1.1 WSL2 Ubuntu 20.04 설치
- [ ] 1.2 `install_ros2_foxy.sh`로 ROS2 Foxy 설치
- [ ] 1.3 `ros-foxy-cartographer*`, `ros-foxy-navigation2`, `ros-foxy-nav2-bringup` 설치
- [ ] 1.4 `STELLA_REMOTE_PC_ROS2_N2` clone 및 `colcon build --symlink-install`

## 2. 네트워크
- [ ] 2.1 `.wslconfig`에 `networkingMode=mirrored` 적용 후 `wsl --shutdown`
- [ ] 2.2 Windows/Hyper-V 방화벽 UDP 7400–7600 허용
- [ ] 2.3 로봇·PC 양쪽 `ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION` 설정
- [ ] 2.4 Discovery Server fallback 설정 문서화

## 3. 검증
- [ ] 3.1 `check_link.sh` 작성 (ping, `ros2 topic list`, `/odom` Hz 확인)
- [ ] 3.2 teleop_keyboard로 거치대 상태 주행 확인
- [ ] 3.3 Cartographer 매핑 → `map_saver_cli`로 지도 저장
- [ ] 3.4 Nav2 + RViz(WSLg)로 2D Pose Estimate / Nav2 Goal 주행 확인
