"""로봇 rosbridge 연결 (규약 A, 서버 쪽 클라이언트).

로봇(또는 가짜 로봇 tools/mock_robot)의 rosbridge에 접속해 `/scan`·`/odom`·`/safety_state`를
구독하고 최신 값과 받은 시각을 보관한다. 끊기면 다시 접속한다.
web 2.1에서 만들었고, 중계기(pi-hub 4.7)가 같은 모듈을 쓰도록 웹 API와 분리했다.
"""
from __future__ import annotations

import asyncio
import json
import logging
import math
import time
from dataclasses import dataclass, field
from typing import Optional

import aiohttp

log = logging.getLogger("robot_link")

# 규약 A 초안 (docs/interfaces.md §2). 이름·타입이 바뀌면 여기만 고친다.
TOPICS = {
    "/scan": "sensor_msgs/LaserScan",
    "/odom": "nav_msgs/Odometry",
    "/safety_state": "std_msgs/String",
}


@dataclass
class Latest:
    msg: Optional[dict] = None
    t: Optional[float] = None  # 받은 시각 (time.monotonic)


@dataclass
class RobotLink:
    url: str = "ws://127.0.0.1:9090"   # [미정] 로봇 rosbridge 주소·포트는 규약 A [결정 필요]
    retry_s: float = 1.0                # pi-hub spec: 1초마다 재접속
    stale_s: float = 1.0                # [제안] 이 시간 동안 값이 안 오면 끊김(lost)으로 본다
    latest: dict = field(default_factory=lambda: {t: Latest() for t in TOPICS})
    connected: bool = False
    ever_connected: bool = False
    _task: Optional[asyncio.Task] = None
    _session: Optional[aiohttp.ClientSession] = None

    # ---- 실행 ----
    async def start(self) -> None:
        self._session = aiohttp.ClientSession()
        self._task = asyncio.create_task(self._run(), name="robot_link")

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        if self._session:
            await self._session.close()
        self.connected = False

    async def _run(self) -> None:
        while True:
            try:
                async with self._session.ws_connect(self.url, heartbeat=None) as ws:
                    self.connected = self.ever_connected = True
                    log.info("로봇 연결: %s", self.url)
                    for topic, typ in TOPICS.items():
                        await ws.send_str(json.dumps({"op": "subscribe", "topic": topic, "type": typ}))
                    async for m in ws:
                        if m.type == aiohttp.WSMsgType.TEXT:
                            self._on_text(m.data)
                        elif m.type in (aiohttp.WSMsgType.ERROR, aiohttp.WSMsgType.CLOSED):
                            break
            except asyncio.CancelledError:
                raise
            except (aiohttp.ClientError, OSError) as e:
                log.debug("로봇 접속 실패: %s", e)
            if self.connected:
                log.warning("로봇 연결 끊김, %.1f초 뒤 재접속", self.retry_s)
            self.connected = False
            await asyncio.sleep(self.retry_s)

    def _on_text(self, data: str) -> None:
        try:
            m = json.loads(data)
        except ValueError:
            return
        if m.get("op") == "publish" and m.get("topic") in self.latest:
            self.latest[m["topic"]] = Latest(m.get("msg"), time.monotonic())
        elif m.get("op") == "status" and m.get("level") == "error":
            log.warning("rosbridge 오류: %s", m.get("msg"))

    # ---- 상태 읽기 ----
    def fresh(self, topic: str) -> bool:
        t = self.latest[topic].t
        return t is not None and time.monotonic() - t <= self.stale_s

    def sensor_state(self, topic: str) -> str:
        """규약 C `sensors` 값: ok / lost / none"""
        if self.latest[topic].t is None:
            return "none"
        return "ok" if self.connected and self.fresh(topic) else "lost"

    def link_state(self) -> str:
        """규약 C `links.pi1_robot` 값: ok / lost / none"""
        if self.connected and any(self.fresh(t) for t in TOPICS):
            return "ok"
        return "lost" if self.ever_connected else "none"

    def odom(self) -> Optional[dict]:
        """규약 C `odom` 형식 {x, y, yaw, v, w}. 값이 없으면 None"""
        msg = self.latest["/odom"].msg
        if not msg:
            return None
        try:
            p = msg["pose"]["pose"]["position"]
            q = msg["pose"]["pose"]["orientation"]
            tw = msg["twist"]["twist"]
            yaw = math.atan2(2 * (q["w"] * q["z"] + q["x"] * q["y"]),
                             1 - 2 * (q["y"] ** 2 + q["z"] ** 2))
            return {"x": round(p["x"], 3), "y": round(p["y"], 3), "yaw": round(yaw, 3),
                    "v": round(tw["linear"]["x"], 3), "w": round(tw["angular"]["z"], 3)}
        except (KeyError, TypeError):
            return None

    def safety(self) -> Optional[str]:
        """`/safety_state`의 mode. [미정] 메시지 형식은 safety 1.1(규약 A)에서 확정"""
        msg = self.latest["/safety_state"].msg
        if not msg:
            return None
        try:
            return json.loads(msg["data"]).get("mode")
        except (KeyError, TypeError, ValueError):
            return None
