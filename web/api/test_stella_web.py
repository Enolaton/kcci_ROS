"""web 2.1 시험: 가짜 로봇(tools/mock_robot)을 띄우고 `GET /api/status`를 확인한다.

실행 (저장소 루트에서): python -m unittest discover -s web/api -v
"""
from __future__ import annotations

import asyncio
import math
import sys
import time
import unittest
from pathlib import Path

from aiohttp.test_utils import TestClient, TestServer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tools" / "mock_robot"))
import mock_robot as mr  # noqa: E402
from robot_link import RobotLink  # noqa: E402
from stella_web import create_app  # noqa: E402

STALE = 0.3
TOKEN = "test-token"  # 시험용 값
AUTH = {"Authorization": f"Bearer {TOKEN}"}


class StatusTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.mock = None
        self.port = None
        await self.start_mock()

    async def asyncTearDown(self):
        if hasattr(self, "client"):
            await self.client.close()
        await self.stop_mock()

    # ---- 도움 함수 ----
    async def start_mock(self, port: int = 0):
        cfg = mr.Config(port=port)
        server, robot, stepper = await mr.start(cfg, mr.Recorder(echo=False))
        self.mock = (server, stepper)
        self.port = server.sockets[0].getsockname()[1]

    async def stop_mock(self):
        if self.mock:
            server, stepper = self.mock
            server.close()
            await server.wait_closed()
            stepper.cancel()
            self.mock = None

    async def open_web(self, url: str):
        link = RobotLink(url=url, retry_s=0.1, stale_s=STALE)
        self.client = TestClient(TestServer(create_app(link, TOKEN)))
        await self.client.start_server()

    async def status(self) -> dict:
        r = await self.client.get("/api/status", headers=AUTH)
        self.assertEqual(r.status, 200)
        return await r.json()

    async def wait_for(self, pred, timeout=3.0) -> dict:
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            s = await self.status()
            if pred(s):
                return s
            await asyncio.sleep(0.05)
        self.fail(f"기다린 상태가 오지 않음: {s}")

    # ---- 시험 ----
    async def test_status_has_mock_robot_values(self):
        await self.open_web(f"ws://127.0.0.1:{self.port}")
        s = await self.wait_for(lambda s: s["links"]["pi1_robot"] == "ok"
                                and s["sensors"]["scan"] == "ok" and s["sensors"]["odom"] == "ok")
        self.assertEqual(set(s), {"auto", "odom", "safety", "links", "sensors"})
        self.assertEqual(set(s["odom"]), {"x", "y", "yaw", "v", "w"})
        self.assertIn(s["safety"], {"boot", "ok", "timeout", "estop"})
        self.assertEqual(s["links"], {"pc_pi1": "ok", "pi1_robot": "ok", "pi1_pi2": "none"})
        self.assertEqual(s["sensors"]["camera"], "none")
        self.assertFalse(s["auto"]["enabled"])

    async def test_no_robot(self):
        await self.stop_mock()
        await self.open_web("ws://127.0.0.1:1")  # 아무도 듣지 않는 주소
        await asyncio.sleep(0.3)
        s = await self.status()
        self.assertEqual(s["links"]["pi1_robot"], "none")
        self.assertEqual(s["sensors"]["scan"], "none")
        self.assertIsNone(s["odom"])
        self.assertEqual(s["safety"], "unknown")

    async def test_robot_lost_and_reconnect(self):
        await self.open_web(f"ws://127.0.0.1:{self.port}")
        await self.wait_for(lambda s: s["links"]["pi1_robot"] == "ok")
        port = self.port
        await self.stop_mock()
        s = await self.wait_for(lambda s: s["links"]["pi1_robot"] == "lost")
        self.assertEqual(s["sensors"]["scan"], "lost")
        self.assertEqual(s["safety"], "unknown")
        await self.start_mock(port)
        await self.wait_for(lambda s: s["links"]["pi1_robot"] == "ok")

    async def test_unknown_path_404(self):
        await self.open_web(f"ws://127.0.0.1:{self.port}")
        r = await self.client.get("/api/nothing", headers=AUTH)
        self.assertEqual(r.status, 404)

    # ---- web 2.2 토큰 인증 ----
    async def test_auth_rejects_missing_or_wrong_token(self):
        await self.open_web(f"ws://127.0.0.1:{self.port}")
        for headers in ({}, {"Authorization": "Bearer wrong"}, {"Authorization": TOKEN},
                        {"Authorization": f"Basic {TOKEN}"}, {"Authorization": "Bearer "}):
            r = await self.client.get("/api/status", headers=headers)
            self.assertEqual(r.status, 401, headers)
            self.assertEqual(await r.json(), {"error": "unauthorized"})
        # 없는 경로도 토큰 확인이 먼저 (경로 존재 여부를 알려 주지 않음)
        r = await self.client.get("/api/nothing")
        self.assertEqual(r.status, 401)

    async def test_auth_accepts_right_token(self):
        await self.open_web(f"ws://127.0.0.1:{self.port}")
        r = await self.client.get("/api/status", headers=AUTH)
        self.assertEqual(r.status, 200)

    async def test_no_auth_mode(self):
        link = RobotLink(url=f"ws://127.0.0.1:{self.port}", retry_s=0.1, stale_s=STALE)
        self.client = TestClient(TestServer(create_app(link, None)))
        await self.client.start_server()
        r = await self.client.get("/api/status")
        self.assertEqual(r.status, 200)


class OdomConvertTest(unittest.TestCase):
    def test_yaw_from_quaternion(self):
        link = RobotLink()
        yaw = 0.7
        link.latest["/odom"].msg = {
            "pose": {"pose": {"position": {"x": 1.2, "y": -0.5, "z": 0.0},
                              "orientation": {"x": 0.0, "y": 0.0,
                                              "z": math.sin(yaw / 2), "w": math.cos(yaw / 2)}}},
            "twist": {"twist": {"linear": {"x": 0.1}, "angular": {"z": -0.2}}},
        }
        self.assertEqual(link.odom(), {"x": 1.2, "y": -0.5, "yaw": 0.7, "v": 0.1, "w": -0.2})

    def test_bad_messages_are_ignored(self):
        link = RobotLink()
        link.latest["/odom"].msg = {"pose": {}}
        link.latest["/safety_state"].msg = {"data": "not json"}
        self.assertIsNone(link.odom())
        self.assertIsNone(link.safety())


if __name__ == "__main__":
    unittest.main()
