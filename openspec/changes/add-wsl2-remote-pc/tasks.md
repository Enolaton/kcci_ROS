## 0. 사전 점검 (로봇·네트워크)
- [ ] 0.1 로봇 SD카드 이미지가 ROS2용인지 확인 (`printenv ROS_DISTRO`), 아니면 ROS2 IMG로 교체
- [ ] 0.2 공유기에서 로봇 IP를 DHCP 예약으로 고정, AP 격리 꺼짐 확인
- [ ] 0.3 PC 이더넷 고정 IP가 DHCP 범위 밖이며 로봇과 같은 서브넷인지 확인
- [ ] 0.4 Windows 이더넷 네트워크 프로필을 "개인(Private)"으로 설정
- [ ] 0.5 PC↔로봇 양방향 `ping` 확인
- [ ] 0.6 로봇 Wi-Fi 절전 모드 해제 (`iw dev wlan0 set power_save off`)

## 1. WSL2 환경
- [ ] 1.1 WSL2 Ubuntu 20.04 설치
- [ ] 1.2 `install_ros2_foxy.sh`로 ROS2 Foxy 설치
- [ ] 1.3 `ros-foxy-cartographer*`, `ros-foxy-navigation2`, `ros-foxy-nav2-bringup` 설치
- [ ] 1.4 `STELLA_REMOTE_PC_ROS2_N2` clone 및 `colcon build --symlink-install`

## 2. 네트워크
- [ ] 2.1 `.wslconfig`에 `networkingMode=mirrored` 적용 후 `wsl --shutdown`
- [ ] 2.2 Windows/Hyper-V 방화벽 UDP 7400–7600 허용
- [ ] 2.3 로봇·PC 양쪽 `ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION` 설정
- [ ] 2.3a PC 이더넷 IP만 사용하도록 Fast DDS `interfaceWhiteList` 설정 (다중 어댑터 대응)
- [ ] 2.3b 인터넷이 없을 때를 대비해 PC를 NTP 기준으로 하는 시간 동기화 방안 확정
- [ ] 2.4 Discovery Server fallback 설정 문서화

## 3. 검증
- [ ] 3.1 `check_link.sh` 작성 (ping, `ros2 topic list`, `/odom` Hz 확인)
- [ ] 3.2 teleop_keyboard로 거치대 상태 주행 확인
- [ ] 3.3 Cartographer 매핑 → `map_saver_cli`로 지도 저장
- [ ] 3.4 Nav2 + RViz(WSLg)로 2D Pose Estimate / Nav2 Goal 주행 확인
