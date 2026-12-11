"""규약 B 가짜 서버 (corridor 1.4). 서버(파이1) 없이 판단 프로그램을 시험한다.

서버처럼 기다리다가 판단이 접속하면 hello로 버전을 맞추고, 합성 또는 녹화 sensor를 보내고,
받은 cmd·state·frame_req를 JSONL로 기록한 뒤 끝나면 요약을 출력한다.
로봇을 움직이지 않는다. 장면과 고장은 명령줄 인자로만 정한다(규약에 없는 메시지를 만들지 않는다).

예)
  python3 fake_server.py --scenario stop --enable-at 1 --duration 12 --log out.jsonl
  python3 fake_server.py --replay scan.jsonl --enable-at 1 --gap 5:1 --restart-at 8
  (다른 창) python3 judge_client.py

sensor 소스
  --scenario open|stop|turn   합성 장면 (아래 SCENARIOS)
  --replay FILE               JSONL 한 줄 = {"stamp", "angle_min", "angle_increment", "ranges",
                              ["range_min", "range_max"]} (ROS LaserScan 모양) 또는 규약 B sensor 모양.
                              녹화 시각 간격으로 재생하고 t·seq는 새로 붙인다. 녹화 파일은 저장소에 넣지 않는다.
시간 옵션의 초는 판단이 처음 접속한 때부터 센다.
필요 패키지: websockets
"""
import argparse
import asyncio
from bisect import bisect_left
from itertools import count
import json
import logging
import math
import os
import time

import websockets

from protocol_b import VERSION, decode_message, finite_number, is_hello

CMD_TIMEOUT = 0.5        # 규약 B-6: cmd가 이만큼 없으면 서버는 로봇에 0, 자동 모드 끔
SENSOR_PERIOD = 0.1
log = logging.getLogger("fake_server")


# 합성 장면 -------------------------------------------------------------------
def synth_scan(front=3.0, left=0.6, right=0.6, default=3.0, n=360):
    """1도 간격 360개 빔. 정면·왼쪽·오른쪽 ±30도 구역을 해당 거리로 채운다."""
    ranges = []
    for i in range(n):
        deg = -180 + i * 360 / n
        r = default
        if abs(deg) <= 30:
            r = front
        elif abs(deg - 90) <= 30:
            r = left
        elif abs(deg + 90) <= 30:
            r = right
        ranges.append(r)
    return {"angle_min": -math.pi, "angle_step": 2 * math.pi / n, "ranges": ranges}


# (시작 초, 장면) 목록. 열린 고리라 로봇이 움직여도 장면은 바뀌지 않는다.
SCENARIOS = {
    "open": [(0, dict())],
    # 정면 상자에서 정지. 8초에 상자를 치운 뒤 운영자가 재시작할 수 있다.
    "stop": [(0, dict()), (3, dict(front=0.4, left=0.5, right=0.5)), (8, dict())],
    # 정면 상자, 왼쪽이 열림 → 회전. 장면이 안 바뀌므로 turn_timeout까지 감
    "turn": [(0, dict()), (3, dict(front=0.4, left=2.0, right=0.5))],
}


def scenario_source(name):
    plan = SCENARIOS[name]

    def at(t):
        params = plan[0][1]
        for start, p in plan:
            if t >= start:
                params = p
        return synth_scan(**params)
    return at


def load_replay(path):
    """JSONL → [(상대 시각, scan)]."""
    frames = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            src = rec.get("scan", rec)
            stamp = rec.get("stamp", rec.get("t"))
            if not finite_number(stamp) or (frames and stamp <= frames[-1][0]):
                raise ValueError(f"{path}:{line_no}: 녹화 시각은 유한하고 앞줄보다 커야 함")
            step = src.get("angle_step", src.get("angle_increment"))
            lo, hi = src.get("range_min", 0.0), src.get("range_max", math.inf)

            def norm(r):
                ok = finite_number(r) and lo <= r <= hi
                return float(r) if ok else None
            frames.append((float(stamp), {"angle_min": float(src["angle_min"]), "angle_step": float(step),
                                          "ranges": [norm(r) for r in src["ranges"]]}))
    if not frames:
        raise SystemExit(f"재생할 줄이 없음: {path}")
    t0 = frames[0][0]
    return [(t - t0, scan) for t, scan in frames]


def replay_source(frames, loop=True):
    """시작 시각 이후의 프레임만 (예정 시각, scan)으로 한 번씩 내보낸다."""
    timestamps = [ts for ts, _ in frames]
    cycle_length = timestamps[-1] + SENSOR_PERIOD

    def schedule(start):
        if loop:
            cycle = int(start / cycle_length)
            offset = cycle * cycle_length
        else:
            offset = 0.0
        index = bisect_left(timestamps, start - offset)
        while True:
            for i in range(index, len(frames)):
                ts, scan = frames[i]
                yield offset + ts, scan
            if not loop:
                return
            cycle += 1
            offset = cycle * cycle_length
            index = 0
    return schedule


def valid_cmd(msg):
    v, w = msg.get("v"), msg.get("w")
    return finite_number(v) and finite_number(w) and 0.0 <= v <= 0.15 and -1.0 <= w <= 1.0


# 서버 -------------------------------------------------------------------------
def parse_span(text):
    if text is None:
        return None
    a, _, b = text.partition(":")
    return float(a), float(b or 1.0)


class FakeServer:
    def __init__(self, source, args, *, replay=None):
        self.source = source
        self.replay = replay
        self.replay_started = False
        self.a = args
        self.t0 = None                  # 첫 접속 시각 (단조 시계)
        self.seq = 0
        self.auto = False
        self.records = []               # 받은 메시지와 서버 사건
        self.done = asyncio.Event()
        self.conn = None
        self.fired = set()

    def rel(self):
        return 0.0 if self.t0 is None else time.monotonic() - self.t0

    def event(self, what, **kw):
        rec = {"rx": round(self.rel(), 3), "event": what, **kw}
        self.records.append(rec)
        log.info("%6.2fs 사건 %s %s", rec["rx"], what, kw or "")

    async def send(self, ws, body, t=None):
        self.seq += 1
        t = (time.time() if t is None else t) + self.a.clock_offset   # 파이1 시계 차이 흉내
        await ws.send(json.dumps({**body, "seq": self.seq, "t": t}))

    async def handler(self, ws, *_):
        if self.conn is not None:
            await ws.close(1013, "busy")
            return
        self.conn = ws
        try:
            await self._session(ws)
        except websockets.ConnectionClosed:
            pass
        finally:
            self.conn = None
            if self.auto:
                self.auto = False
                self.event("auto_off", why="disconnected")   # 끊기면 자동 모드 끔
            self.event("disconnected")

    async def _session(self, ws):
        try:
            hello = decode_message(await asyncio.wait_for(ws.recv(), 2.0))
        except asyncio.TimeoutError:
            hello = None
        if not is_hello(hello, "judge"):
            self.event("no_hello")
            return
        if self.t0 is None:
            self.t0 = time.monotonic()
        await ws.send(json.dumps({"type": "hello", "seq": 0, "t": time.time(),
                                  "role": "server", "version": self.a.version}))
        if hello["version"] != self.a.version:
            self.event("version_mismatch", got=hello.get("version"))
            await ws.close()
            return
        self.event("connected")
        await self.send(ws, {"type": "enable", "on": self.auto})   # 접속 직후 1회
        self.last_cmd = time.monotonic()
        tasks = [asyncio.create_task(self._sensor_loop(ws)),
                 asyncio.create_task(self._control_loop(ws))]
        try:
            async for raw in ws:
                self._record(raw)
        finally:
            for task in tasks:
                task.cancel()
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for result in results:
                if isinstance(result, Exception) and not isinstance(result, websockets.ConnectionClosed):
                    log.error("가짜 서버 송신 작업 실패: %s", result, exc_info=result)

    def _record(self, raw):
        rx = round(self.rel(), 3)
        msg = decode_message(raw)
        if msg is None:
            self.records.append({"rx": rx, "bad": True})
            log.warning("형식이 틀린 메시지 무시")
            return
        record = {"rx": rx, "msg": msg}
        if msg.get("type") == "cmd":
            if valid_cmd(msg):
                self.last_cmd = time.monotonic()
            else:
                record = {"rx": rx, "bad": True, "cmd_out_of_range": True}
                log.warning("유효하지 않은 cmd 무시")
        self.records.append(record)

    async def _sensor_loop(self, ws):
        a = self.a
        gap, lost = parse_span(a.gap), parse_span(a.robot_lost)
        stale_done = bad_done = False
        was_gap = was_lost = False
        start = self.rel()
        if self.replay is None:
            scans = ((start + i * SENSOR_PERIOD, None) for i in count())
        else:
            scans = self.replay(start if self.replay_started else 0.0)
            self.replay_started = True
        for due, recorded_scan in scans:
            await asyncio.sleep(max(0.0, due - self.rel()))
            t = self.rel()
            in_gap = bool(gap and gap[0] <= t < gap[0] + gap[1])
            if in_gap != was_gap:
                was_gap = in_gap
                self.event("gap_start" if in_gap else "gap_end")
            if not in_gap:
                robot_ok = not (lost and lost[0] <= t < lost[0] + lost[1])
                if (not robot_ok) != was_lost:
                    was_lost = not robot_ok
                    self.event("robot_lost_start" if was_lost else "robot_lost_end")
                scan = self.source(t) if recorded_scan is None else recorded_scan
                body = {"type": "sensor", "scan": scan,
                        "odom": {"x": 0.0, "y": 0.0, "yaw": 0.0, "v": 0.0, "w": 0.0},
                        "safety": "ok", "robot_ok": robot_ok}
                if a.stale is not None and not stale_done and t >= a.stale:
                    stale_done = True
                    self.event("send_stale")
                    await self.send(ws, body, t=time.time() - 1.0)
                elif a.bad is not None and not bad_done and t >= a.bad:
                    bad_done = True
                    self.event("send_bad")
                    await ws.send("{not json")
                    await self.send(ws, {**body, "scan": {"angle_min": 0, "angle_step": 0, "ranges": []}})
                else:
                    await self.send(ws, body)

    async def _control_loop(self, ws):
        a = self.a
        fired = self.fired                       # 재접속해도 같은 사건을 다시 일으키지 않음
        while True:
            t = self.rel()
            plan = [("enable", a.enable_at), ("disable", a.disable_at), ("close", a.close_at)]
            plan += [(f"restart@{r}", r) for r in a.restart_at]
            for key, at in plan:
                if at is not None and key not in fired and t >= at:
                    fired.add(key)
                    if key == "close":
                        self.event("server_close")
                        await ws.close()
                        return
                    if key.startswith("restart"):
                        self.event("restart")            # 운영자가 정지 → 시작을 누름
                        await self.send(ws, {"type": "enable", "on": False})
                        self.auto = True
                        await self.send(ws, {"type": "enable", "on": True})
                        continue
                    self.auto = key == "enable"
                    self.event(key)
                    await self.send(ws, {"type": "enable", "on": self.auto})
            if self.auto and time.monotonic() - self.last_cmd >= CMD_TIMEOUT:
                self.auto = False                    # 규약 B-6: 로봇에 0, 자동 모드 끔
                self.event("judge_lost", action="robot_zero_and_auto_off")
                await self.send(ws, {"type": "enable", "on": False})
            await asyncio.sleep(0.02)

    async def serve(self):
        async with websockets.serve(self.handler, self.a.host, self.a.port) as srv:
            port = srv.sockets[0].getsockname()[1] if hasattr(srv, "sockets") else self.a.port
            self.port = port
            log.info("대기 중 %s:%s (판단 접속을 기다림)", self.a.host, port)
            self.ready.set()
            while self.t0 is None:
                await asyncio.sleep(0.05)
            while self.rel() < self.a.duration:
                await asyncio.sleep(0.05)
            if self.conn is not None:
                await self.conn.close()
                await asyncio.sleep(0.1)

    async def run(self):
        self.ready = asyncio.Event()
        await self.serve()
        return summarize(self.records)


# 요약 -------------------------------------------------------------------------
def summarize(records):
    msgs = [r for r in records if "msg" in r]
    cmds = [r for r in msgs if r["msg"].get("type") == "cmd"]
    states = [r for r in msgs if r["msg"].get("type") == "state"]
    gaps = [b["rx"] - a["rx"] for a, b in zip(cmds, cmds[1:])]
    seq_gaps, prev = 0, None
    for r in msgs:                                    # 판단이 보낸 전체 메시지 기준
        s = r["msg"].get("seq")
        if isinstance(s, int):
            if prev is not None and s > prev + 1:
                seq_gaps += s - prev - 1
            prev = s
    transitions, last = [], None
    for r in states:
        key = (r["msg"].get("state"), r["msg"].get("reason"))
        if key != last:
            transitions.append({"rx": r["rx"], "state": key[0], "reason": key[1],
                                "front_m": r["msg"].get("front_m")})
            last = key
    events = [r for r in records if "event" in r]
    # 사건 뒤 첫 0 명령까지 걸린 시간 (참고: 다음 명령 도착 간격 기준)
    to_zero = []
    for e in events:
        if e["event"] in ("disable", "judge_lost", "gap_start", "robot_lost_start", "server_close"):
            z = next((c for c in cmds if c["rx"] >= e["rx"] and c["msg"]["v"] == 0 and c["msg"]["w"] == 0), None)
            to_zero.append({"event": e["event"], "at": e["rx"], "first_zero_after": None if z is None else round(z["rx"] - e["rx"], 3)})
    return {
        "cmd_count": len(cmds),
        "cmd_interval_mean": round(sum(gaps) / len(gaps), 3) if gaps else None,
        "cmd_interval_max": round(max(gaps), 3) if gaps else None,
        "cmd_gaps_over_0_5s": sum(g >= CMD_TIMEOUT for g in gaps),
        "seq_gaps": seq_gaps,
        "bad_messages": sum(1 for r in records if r.get("bad")),
        "cmd_out_of_range": sum(1 for r in records if r.get("cmd_out_of_range")),
        "events": [{k: v for k, v in e.items()} for e in events],
        "transitions": transitions,
        "first_zero_cmd": to_zero,
    }


def main():
    ap = argparse.ArgumentParser(description="규약 B 가짜 서버", formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__)
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--scenario", choices=sorted(SCENARIOS), default="stop")
    src.add_argument("--replay", metavar="FILE")
    ap.add_argument("--host", default=os.environ.get("FAKE_SERVER_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("FAKE_SERVER_PORT", "8765")))
    ap.add_argument("--version", default=VERSION, help="보낼 규약 버전 (버전 불일치 시험용)")
    ap.add_argument("--duration", type=float, default=15.0, help="첫 접속부터 몇 초 돌릴지")
    ap.add_argument("--enable-at", type=float, help="이 초에 enable on (기본: 켜지 않음)")
    ap.add_argument("--disable-at", type=float)
    ap.add_argument("--restart-at", type=float, action="append", default=[], metavar="초",
                    help="이 초에 운영자 재시작(off → on). 여러 번 줄 수 있음")
    ap.add_argument("--clock-offset", type=float, default=0.0, metavar="초",
                    help="보내는 t에 더할 값 (파이1 시계가 앞선 경우 시험)")
    ap.add_argument("--gap", metavar="시작:길이", help="이 구간 동안 sensor를 보내지 않음")
    ap.add_argument("--robot-lost", metavar="시작:길이", help="이 구간 동안 robot_ok=false")
    ap.add_argument("--stale", type=float, metavar="초", help="이 초에 1초 오래된 sensor 1개")
    ap.add_argument("--bad", type=float, metavar="초", help="이 초에 형식이 틀린 메시지 2개")
    ap.add_argument("--close-at", type=float, metavar="초", help="이 초에 서버가 연결을 끊음")
    ap.add_argument("--log", metavar="FILE", help="받은 메시지·사건 JSONL 기록")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        srv = (FakeServer(None, a, replay=replay_source(load_replay(a.replay))) if a.replay
               else FakeServer(scenario_source(a.scenario), a))
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
        ap.error(f"녹화 파일을 읽지 못함: {exc}")
    try:
        summary = asyncio.run(srv.run())
    except KeyboardInterrupt:
        summary = summarize(srv.records)
    if a.log:
        with open(a.log, "w", encoding="utf-8") as f:
            for r in srv.records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
