# Design: WSL2 원격 PC

## Context
- ROS2 DDS 탐색은 UDP 멀티캐스트(239.255.0.1:7400) 기반이다.
- WSL2 기본 NAT 모드에서는 멀티캐스트가 LAN으로 나가지 않는다.

## Decisions
1. **mirrored 네트워킹 우선** — `%USERPROFILE%\.wslconfig`
   ```ini
   [wsl2]
   networkingMode=mirrored
   ```
   Hyper-V 방화벽 및 Windows 방화벽에서 UDP 7400–7600 인바운드 허용.
2. **Fallback: Fast DDS Discovery Server** — 멀티캐스트가 막힌 망(기업망, Tailscale 경유)에서는
   PC에서 `fastdds discovery -i 0 -p 11811` 실행, 양쪽에 `ROS_DISCOVERY_SERVER=<PC IP>:11811` 설정.
3. **통일 변수**: `ROS_DOMAIN_ID=30`(임의 고정), `RMW_IMPLEMENTATION=rmw_fastrtps_cpp`.
4. **시간 동기화**: 로봇 `ntpdate ntp.ubuntu.com` (매뉴얼 절차), WSL2는 호스트 시간 사용.

## Alternatives Considered
- Windows 네이티브 ROS2(RoboStack Humble/Jazzy): 로봇 Foxy와 배포판 불일치 → 기각
- Docker Desktop: WSL2와 동일한 네트워크 문제 + 추가 계층 → 기각

## Risks
- Foxy EOL: 장기적으로 로봇 OS를 22.04/Humble로 올릴 때 이 change를 재작성해야 함
- Wi-Fi 품질에 따라 `/scan`, `/map` 지연

## Network Topology (유선 PC + 무선 로봇)
- PC는 이더넷 고정 IP, 로봇은 Wi-Fi(DHCP 예약). 같은 공유기·같은 서브넷이 전제.
- 유선↔무선 구간에서는 멀티캐스트 탐색이 불안정할 수 있어 **Discovery Server(unicast)를 기본안**으로 한다.
  PC가 고정 IP이므로 로봇 쪽 설정이 `ROS_DISCOVERY_SERVER=<PC_IP>:11811` 한 줄로 끝난다.
- PC에 어댑터(이더넷, Wi-Fi, Hyper-V, 이후 Tailscale)가 여럿이면 DDS가 잘못된 주소를 알릴 수 있으므로
  `interfaceWhiteList`로 이더넷 IP만 사용한다.
- 시간 동기화는 인터넷이 없을 수 있으므로 PC를 NTP 기준으로 두는 방안을 준비한다 (TF 시간 오류 방지).
- 로봇 Wi-Fi는 절전 모드를 끄고, 가능하면 5 GHz를 쓴다.
- 상세 구성도: `docs/architecture.md`
