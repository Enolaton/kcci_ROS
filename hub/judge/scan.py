"""규약 B `sensor.scan`에서 정면·왼쪽·오른쪽 구역 거리를 구한다."""
from dataclasses import dataclass
import math

from .config import JudgeConfig


@dataclass(frozen=True)
class SectorReading:
    min_m: float | None      # 구역 안 유효 빔의 최솟값. 유효 빔이 없으면 None
    valid_ratio: float       # 구역 안 빔 중 유효 빔 비율 (0~1)
    observed: bool           # valid_ratio가 설정 기준 이상인가

    def clear_beyond(self, dist: float) -> bool:
        """구역이 관측됐고 가장 가까운 물체가 dist 이상 떨어져 있으면 True."""
        return self.observed and (self.min_m is None or self.min_m >= dist)


def _wrap(angle: float) -> float:
    return math.atan2(math.sin(angle), math.cos(angle))


def _valid(r, cfg: JudgeConfig) -> bool:
    return (isinstance(r, (int, float)) and not isinstance(r, bool)
            and math.isfinite(r) and cfg.range_min <= r <= cfg.range_max)


def sector(scan: dict, center: float, half: float, cfg: JudgeConfig) -> SectorReading:
    angle_min = float(scan["angle_min"])
    step = float(scan["angle_step"])
    total = 0
    valid = []
    for i, r in enumerate(scan["ranges"]):
        if abs(_wrap(angle_min + i * step - center)) > half:
            continue
        total += 1
        if _valid(r, cfg):
            valid.append(float(r))
    ratio = len(valid) / total if total else 0.0
    return SectorReading(min(valid) if valid else None, ratio,
                         total > 0 and ratio >= cfg.min_valid_ratio)


def _coverage(scan: dict, look: float, cfg: JudgeConfig) -> float:
    """정면 |각| <= look 범위의 관측 비율.

    범위를 오른쪽·가운데·왼쪽 3묶음으로 나누고, 각 묶음의 유효 빔 수를 "기대 빔 수"
    (묶음 폭 / angle_step)로 나눈다. 받은 빔이 아니라 기대 빔 기준이라 잘려서 온 스캔도
    빠진 각도만큼 관측이 모자란 것으로 센다. 받은 빔이 범위 양 끝까지 닿지 않으면 0을 돌려준다.
    """
    angle_min = float(scan["angle_min"])
    step = abs(float(scan["angle_step"]))
    if step > cfg.max_angle_step:
        return 0.0                                   # 너무 성긴 스캔: 빔 몇 개로 통로를 판단하지 않음
    good = [0, 0, 0]
    lo = hi = None
    for i, r in enumerate(scan["ranges"]):
        ang = _wrap(angle_min + i * float(scan["angle_step"]))
        if abs(ang) > look + step:
            continue
        lo = ang if lo is None else min(lo, ang)
        hi = ang if hi is None else max(hi, ang)
        if abs(ang) <= look and _valid(r, cfg):
            good[0 if ang < -look / 3 else (2 if ang > look / 3 else 1)] += 1
    if lo is None or lo > -look + step or hi < look - step:
        return 0.0                                   # 범위 끝까지 빔이 안 옴 (잘린 스캔)
    expected = max(1.0, (2 * look / 3) / step)
    return min(min(1.0, g / expected) for g in good)


def front_corridor(scan: dict, cfg: JudgeConfig) -> SectorReading:
    """차체 폭 통로(x>0, |y|<=half_width) 안 물체까지의 앞쪽 거리(x)와 통로 관측 여부.

    관측 여부: 통로를 정지 거리(stop_dist)까지 지나는 빔 범위(|각| <= atan(half_width/stop_dist))와
    재시작 확인 거리(clear_dist)까지 지나는 범위를 각각 검사해(_coverage), 둘 다
    min_valid_ratio 이상이어야 한다. valid_ratio는 둘 중 낮은 값이다.
    """
    ratio = min(_coverage(scan, math.atan2(cfg.half_width, cfg.stop_dist), cfg),
                _coverage(scan, math.atan2(cfg.half_width, cfg.clear_dist), cfg))
    angle_min = float(scan["angle_min"])
    step = float(scan["angle_step"])
    xs = []
    for i, r in enumerate(scan["ranges"]):
        ang = _wrap(angle_min + i * step)
        if _valid(r, cfg) and abs(ang) < math.pi / 2:
            x, y = r * math.cos(ang), r * math.sin(ang)
            if abs(y) <= cfg.half_width:
                xs.append(x)
    return SectorReading(min(xs) if xs else None, ratio, ratio > 0 and ratio >= cfg.min_valid_ratio)


def nearest(scan: dict, cfg: JudgeConfig) -> SectorReading:
    """360° 전체에서 가장 가까운 유효 물체 (제자리 회전 안전 확인용)."""
    return sector(scan, 0.0, math.pi, cfg)


def read_sectors(scan: dict, cfg: JudgeConfig) -> tuple[SectorReading, SectorReading, SectorReading]:
    """(정면 통로, 왼쪽, 오른쪽) 구역 값을 돌려준다."""
    return (front_corridor(scan, cfg),
            sector(scan, cfg.side_center_angle, cfg.side_half_angle, cfg),
            sector(scan, -cfg.side_center_angle, cfg.side_half_angle, cfg))
