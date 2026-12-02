# Design: Jetson 허브

## Context
- Foxy는 Ubuntu 20.04용 바이너리 패키지를 제공한다.
- Jetson Nano의 기본 OS는 JetPack 4.x(Ubuntu 18.04 계열)로 알려져 있다 **[추정, 확인 필요]**.
- Jetson Nano는 메모리 4GB(또는 2GB)에 Cortex-A57 4코어로, Cartographer·Nav2를 돌리기에 여유가 크지 않을 수 있다.

## Decisions
1. **OS·Foxy 실행 방식 선택지**
   | 방식 | 장점 | 단점 |
   |---|---|---|
   | JetPack 4.x + Foxy Docker 컨테이너 | OS 교체 없이 시도 가능 | GPU·장치 접근, 네트워크 모드 설정 필요 |
   | Ubuntu 20.04 커뮤니티 이미지 | 네이티브 설치 | 비공식 이미지, 지원 위험 |
   | Jetson을 웹·관제 전용으로 두고 ROS 노드는 Ubuntu PC 유지 | Jetson 부담 최소 | Ubuntu PC가 계속 필요 |
   먼저 Docker 방식을 시험하고, 실패하면 나머지로 전환한다.
2. **네트워크:** 컨테이너는 `--network host`로 실행해 DDS가 호스트 네트워크를 그대로 쓰게 한다.
   Jetson을 Discovery Server로 두고 로봇은 `ROS_DISCOVERY_SERVER=<JETSON_IP>:11811`로 연결한다.
3. **인터페이스 제한:** Fast DDS `interfaceWhiteList`로 Jetson의 유선(또는 사용 중인) 인터페이스만 쓴다.
4. **시간 동기화:** 인터넷이 없을 수 있으므로 Jetson을 NTP 기준으로 두는 방안을 준비한다.
5. **실행 위치 판정 기준(예시, 측정 후 확정):** SLAM·Nav2 실행 중 메모리 여유와 CPU 사용률, `/scan`·`/odom` 지연으로
   판정한다. 기준에 못 미치면 Nav2는 Ubuntu PC에서 실행한다.

## Risks
- Foxy 컨테이너가 Jetson(arm64, L4T)에서 동작하지 않을 수 있다
- 자원 부족으로 SLAM·Nav2가 불안정할 수 있다
- 전원 용량 부족(로봇 위 설치 시)

## Open Questions
- Jetson Nano 모델과 현재 OS 버전
- Jetson 연결 방식(유선/Wi-Fi), 설치 위치
- 현재 Ubuntu 원격 PC를 이후 계속 쓸지
