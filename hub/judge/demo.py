"""합성 라이다로 상태 머신을 0.1초마다 돌려 보는 데모 (corridor 1.2 확인용).

실행: hub 폴더에서 `python3 -m judge.demo`
기본 모드는 상자가 나타나면 정지하고, 전방이 빈 뒤 운영자 재시작을 흉내 낸다.
--test-turn을 지정하면 합성 스캔으로 통제 시험의 회전을 보여 준다.
"""
import argparse
import json
import math

from .config import JudgeConfig
from .state_machine import Judge


def _scan(front, left=1.0, right=1.0):
    ranges = []
    for i in range(360):
        deg = -180 + i
        r = 3.0
        if abs(deg) <= 30:
            r = front
        elif abs(deg - 90) <= 30:
            r = left
        elif abs(deg + 90) <= 30:
            r = right
        ranges.append(r)
    return {"angle_min": -math.pi, "angle_step": math.radians(1), "ranges": ranges}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test-turn", action="store_true", help="통제 시험용 회전 시연")
    args = parser.parse_args()
    judge = Judge(JudgeConfig(allow_test_turn=args.test_turn))
    t = 0.0
    seq = 0
    plan = [(1.0, _scan(3.0)), (2.0, _scan(0.4, left=2.0)), (1.0, _scan(3.0))]
    judge.on_enable(True, t)
    last = None

    def show(out):
        print(f"t={t:4.1f}s", json.dumps(out.cmd_msg()), json.dumps(out.state_msg(), ensure_ascii=False))

    for seconds, scan in plan:
        for _ in range(round(seconds / judge.cfg.tick)):
            t = round(t + judge.cfg.tick, 3)
            seq += 1
            judge.on_sensor({"type": "sensor", "seq": seq, "t": t, "scan": scan, "robot_ok": True}, t)
            out = judge.tick(t)
            line = (out.state, out.reason)
            if line != last:
                show(out)
                last = line
    if not args.test_turn:
        print("운영자 재시작 (off → on)")
        judge.on_enable(False, t)
        judge.on_enable(True, t)
        show(judge.tick(t))


if __name__ == "__main__":
    main()
