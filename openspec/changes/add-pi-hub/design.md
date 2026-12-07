# Design: 파이2 판단 허브

## Context
- Foxy는 Ubuntu 20.04용 바이너리 패키지를 제공한다. 파이2는 Ubuntu 24.04(Jazzy 대응)다.
- 로봇(ODROID-C4)은 Foxy를 유지한다 (업그레이드는 범위 밖).
- Jazzy ↔ Foxy 사이의 DDS 통신은 같은 RMW(Fast DDS)라도 문제가 생길 수 있다 **[추정, 시험 필요]**.
- 파이1은 Raspberry Pi OS라 ROS2가 기본으로 없다. 파이1 ↔ 파이2 연결은 ROS 토픽 외 방식도 후보다.

## Decisions
1. **파이2 ROS2 환경 선택지**
   | 방식 | 장점 | 단점 |
   |---|---|---|
   | Ubuntu 24.04 + Jazzy 직접 설치 (기본) | 네이티브 성능, 설치 단순 | Foxy 로봇과 통신 호환 시험 필요 |
   | Foxy Docker 컨테이너 | 로봇과 같은 배포판 | 컨테이너 네트워크·장치 설정, CPU 추론과 자원 경합 |
   | 로봇 쪽에서 중계 프로그램 | 파이2는 최신 유지 | 로봇 자원(ODROID) 부담, 구성 복잡 |
   먼저 Jazzy 직접 설치로 통신을 시험하고, 안 되면 Foxy Docker로 전환한다. **판정 기한: 12/10.**
2. **네트워크:** 파이2를 Discovery Server로 두고 로봇은 `ROS_DISCOVERY_SERVER=<PI2_IP>:11811`로 연결한다. Docker를 쓰면 `--network host`.
3. **인터페이스 제한:** Fast DDS `interfaceWhiteList`로 사용 중인 인터페이스만 쓴다.
4. **시간 동기화:** 지연 측정과 TF 시간 오류 방지를 위해 chrony 등으로 맞춘다. 기준 장치는 시험 때 정한다.
5. **파이 간 통신 선택(1단계):** 영상 전송 방식(ROS 토픽 / RTSP 등)과 1차 가공 분담(압축·축소·검출)은 지연·손실·CPU 사용률을 측정해 고르고, 선택은 `docs/interfaces.md` §3에 기록한다. 3단계에서 파이1을 웹 서버로 바꿀 때 재사용하도록 설정은 파일로 분리한다.

## Risks
- Jazzy ↔ Foxy 토픽이 오가지 않을 수 있다 → Docker 또는 중계로 전환
- 파이2 CPU가 사람 인식과 ROS 통신을 동시에 감당하지 못할 수 있다 → 12/11 측정, 필요 시 HAT
- 전원 용량(5V 5A)·발열 → Active Cooler

## Open Questions
- 파이2 메모리(4GB/8GB), 저장 장치(SD/NVMe)
- 파이 연결 방식(유선/Wi-Fi), IP, 설치 위치 (로봇 탑재는 후속 옵션)
- 현재 Ubuntu 원격 PC를 이후 계속 쓸지 (기준선·개발 보조용으로 유지 제안)
