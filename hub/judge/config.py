"""판단 내부 설정값.

규약 B-4에 따라 정지·회전 기준값은 규약이 아니라 판단 쪽 설정이다.
모든 값은 [초안]이며 시험(corridor 3.2, 3.7)으로 확정한다. 초기값은 보수적으로 잡았다.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class JudgeConfig:
    # 거리 기준 (m)
    stop_dist: float = 0.50        # 정면 장애물이 이보다 가까우면 정지
    clear_dist: float = 0.80       # 정면이 이보다 멀어야 다시 전진 (stop_dist보다 크게 두어 떨림 방지)
    free_min: float = 0.80         # 회전할 쪽의 최소 여유
    frame_req_dist: float = 1.00   # 정면 장애물이 이 안에 있으면 영상 요청 (규약 B `frame_req`)

    # 정면은 부채꼴이 아니라 차체 폭 통로(x>0, |y|<=half_width)로 본다 (12/11 Claude·Codex 합의).
    # half_width = 차체 반폭 + 여유. STELLA N2 실측 전 [추정]값이다.
    half_width: float = 0.20
    # 제자리 회전 때 라이다 중심에서 이 거리 안(360°)에 물체가 있으면 돌지 않는다 [추정, 실측 필요]
    rotate_clear: float = 0.30
    # 정면 관측에 쓸 수 있는 최대 빔 간격. 이보다 성긴 스캔은 정면 "모름"으로 본다 [추정, 실제 라이다 해상도로 확인]
    max_angle_step: float = math.radians(1.5)

    # 구역 각도 (rad, 앞 0, 왼쪽 +). 차체 폭·회전 시 모서리 영역은 시험으로 맞춘다.
    side_center_angle: float = math.radians(90)
    side_half_angle: float = math.radians(30)

    # 라이다 유효 범위 (m). 범위 밖이나 null·NaN·inf는 "측정 불가"로 본다.
    range_min: float = 0.05
    range_max: float = 8.0
    # 구역 안 유효 빔 비율이 이보다 낮으면 그 구역은 "모름"이다. 정면이 모름이면 정지한다.
    # 긴 복도에서 정면이 범위 밖(빈 공간)으로 읽히는지는 로봇 녹화로 확인해야 한다.
    min_valid_ratio: float = 0.30

    # 속도
    v_forward: float = 0.10        # 전진 속도 (m/s)
    v_max: float = 0.15            # 규약 B 상한 [초안]
    w_turn: float = 0.60           # 회전 속도 (rad/s)
    w_max: float = 1.00            # 규약 B 범위

    # 시간 (s)
    tick: float = 0.10             # cmd·state 주기
    sensor_timeout: float = 0.50   # 이 동안 sensor가 없으면 STOP/link_lost
    sensor_max_age: float = 0.30   # t가 이보다 오래된 sensor는 버림 (규약 B-5)
    clock_skew: float = 0.10       # 보낸 쪽 시계가 이만큼까지 앞서도 받아들임 (두 파이 시계 차이 [추정, 실측 필요])
    turn_timeout: float = 6.0      # TURN 상한
    clear_confirm: float = 0.30    # 정면이 이만큼 연속으로 비어 있어야 전진 재개
    person_max_age: float = 0.50   # 이보다 오래된 사람 판정은 "모름"(null)
    allow_test_turn: bool = False  # 사람이 없는 통제 시험에서만 제자리 회전 허용
