"""규약 B 판단 클라이언트 (최소판, corridor 1.4용. 3.1에서 다듬는다).

서버(또는 가짜 서버)에 접속해 hello로 버전을 맞추고, 받은 sensor·enable을 판단 코어에 넣고,
0.1초마다 cmd·state를 보낸다. frame_req는 값이 바뀔 때만 보낸다.
연결이 끊겨도 판단 코어(Judge)는 그대로 유지한다. 정지 잠금이 재접속만으로 풀리지 않게 하기 위해서다.
끊긴 동안은 cmd를 보낼 곳이 없고, 다시 붙으면 sensor가 없던 시간 때문에 STOP/link_lost로 시작한다. 1초 뒤 다시 접속한다.

실행: hub 폴더에서 `python3 judge_client.py --url ws://<서버 주소>:<포트>`
주소는 인자나 환경 변수 JUDGE_SERVER_URL로만 준다(저장소에 IP를 쓰지 않는다).
필요 패키지: websockets
"""
import argparse
import asyncio
import json
import logging
import os
import time

import websockets

from judge import Judge, JudgeConfig
from protocol_b import VERSION, decode_message, is_hello

log = logging.getLogger("judge_client")


class Session:
    """접속 1회 동안의 상태. 접속이 끝나면 버린다."""

    def __init__(self, ws, judge: Judge):
        self.ws = ws
        self.judge = judge
        self.seq = 0
        self.rx_seq = None
        self.seq_gaps = 0
        self.bad = 0
        self.frame_req = False
        self.synced = False      # 접속 뒤 첫 enable(상태 동기화)을 받았는가

    async def send(self, body: dict) -> None:
        self.seq += 1
        await self.ws.send(json.dumps({**body, "seq": self.seq, "t": time.time()}))

    def on_message(self, raw) -> None:
        now = time.monotonic()   # 타임아웃은 이쪽 단조 시계, sensor의 t 비교는 벽시계(wall_now)
        # 규약 B의 바이너리 frame은 추론 연결 단계에서 처리한다.
        if isinstance(raw, bytes):
            return
        msg = decode_message(raw)
        if msg is None:
            self.bad += 1
            log.warning("형식이 틀린 메시지 무시 (%d번째)", self.bad)
            return
        kind, seq = msg["type"], msg["seq"]
        if self.rx_seq is not None:
            if seq <= self.rx_seq:
                log.warning("중복·역순 메시지 무시: %s seq=%d (직전 %d)", kind, seq, self.rx_seq)
                return
            if seq > self.rx_seq + 1:
                self.seq_gaps += seq - self.rx_seq - 1
                log.info("seq 건너뜀 %d -> %d", self.rx_seq, seq)
        self.rx_seq = seq
        if kind == "sensor":
            if not self.judge.on_sensor(msg, now, wall_now=time.time()):
                log.debug("sensor 버림 (누적 %d)", self.judge.dropped_stale)
        elif kind == "enable":
            on = msg.get("on")
            if isinstance(on, bool):
                before = self.judge.refused_starts
                sync = not self.synced           # 접속 직후 첫 enable은 동기화(운영자 조작 아님)
                self.synced = True
                self.judge.on_enable(on, now, sync=sync)
                log.info("enable %s%s", on, " (접속 동기화)" if sync else "")
                if self.judge.refused_starts != before:
                    log.warning("시작 거절: %s", self.judge.last_refusal)
            else:
                self.bad += 1
        elif kind == "hello":
            pass                                     # 접속 직후에만 확인
        else:
            log.debug("처리하지 않는 메시지 %s", kind)

    async def tick_loop(self, period: float) -> None:
        nxt = time.monotonic()
        while True:
            out = self.judge.tick(time.monotonic())
            await self.send(out.cmd_msg())
            await self.send(out.state_msg())
            if out.frame_req != self.frame_req:
                self.frame_req = out.frame_req
                await self.send({"type": "frame_req", "on": out.frame_req})
            nxt += period
            await asyncio.sleep(max(0.0, nxt - time.monotonic()))


async def handshake(ws, timeout: float = 2.0) -> str:
    await ws.send(json.dumps({"type": "hello", "seq": 0, "t": time.time(),
                              "role": "judge", "version": VERSION}))
    try:
        msg = decode_message(await asyncio.wait_for(ws.recv(), timeout))
    except asyncio.TimeoutError:
        msg = None
    if not is_hello(msg, "server"):
        log.warning("유효한 서버 hello를 받지 못함")
        return "bad_hello"
    if msg["version"] != VERSION:
        log.error("규약 버전이 다름: %s (내 버전 %s). 연결을 끊는다", msg["version"], VERSION)
        return "version"
    return "ready"


async def receive_loop(ws, session):
    async for raw in ws:
        session.on_message(raw)


async def run_once(url: str, judge: Judge) -> str:
    """한 번 접속해서 끊길 때까지 돈다. 끝난 이유를 돌려준다."""
    async with websockets.connect(url) as ws:
        status = await handshake(ws)
        if status != "ready":
            return status
        s = Session(ws, judge)
        ticker = asyncio.create_task(s.tick_loop(judge.cfg.tick))
        receiver = asyncio.create_task(receive_loop(ws, s))
        try:
            done, _ = await asyncio.wait((ticker, receiver), return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                task.result()
        finally:
            s.judge.on_disconnect(time.monotonic())   # 끊긴 순간 가동 중이면 정지 잠금
            ticker.cancel()
            receiver.cancel()
            await asyncio.gather(ticker, receiver, return_exceptions=True)
            log.info("연결 종료: seq 건너뜀 %d, 형식 오류 %d, 버린 sensor 누적 %d",
                     s.seq_gaps, s.bad, s.judge.dropped_stale)
        return "closed"


async def run(url: str, cfg: JudgeConfig, retry: float = 1.0, once: bool = False) -> None:
    judge = Judge(cfg)                               # 재접속해도 같은 판단 코어를 쓴다
    while True:
        try:
            why = await run_once(url, judge)
        except (OSError, websockets.ConnectionClosed, websockets.InvalidHandshake) as e:
            why = f"error: {e.__class__.__name__}"
        log.info("연결 끝 (%s)", why)
        if once or why == "version":
            return
        await asyncio.sleep(retry)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default=os.environ.get("JUDGE_SERVER_URL", "ws://127.0.0.1:8765"))
    ap.add_argument("--once", action="store_true", help="끊기면 재접속하지 않고 끝냄")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    try:
        asyncio.run(run(a.url, JudgeConfig(), once=a.once))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
