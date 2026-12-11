"""stella_web: 서버(파이1) 웹 API (규약 C). web 2.1 골격.

지금은 `GET /api/status`만 있다. 로봇 값은 RobotLink(규약 A)에서 읽고,
판단(규약 B)·카메라는 아직 연결하지 않아 비어 있는 값으로 보낸다.
토큰 인증(2.2), `POST /api/auto`(2.3), `POST /api/estop`(2.5)은 다음 작업이다.

실행 (저장소 루트에서, 가짜 로봇을 먼저 띄운 뒤):
    python web/api/stella_web.py --robot-url ws://127.0.0.1:9090
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from aiohttp import web

sys.path.insert(0, str(Path(__file__).resolve().parent))
from robot_link import RobotLink  # noqa: E402

LINK_KEY = web.AppKey("robot_link", RobotLink)


def build_status(link: RobotLink) -> dict:
    """규약 C `GET /api/status` 응답 (docs/interfaces.md §4 예시 형식)."""
    robot_ok = link.link_state() == "ok"
    return {
        # 판단 미연결: 자동 모드 값은 규약 B `state`를 받는 pi-hub 4.7 이후 채운다
        "auto": {"enabled": False, "state": None, "reason": None, "front_m": None, "person": None},
        "odom": link.odom(),
        # [제안] 로봇이 끊겼으면 마지막 값 대신 "unknown". 값 목록은 규약 A(safety 1.1)에서 확정
        "safety": (link.safety() or "unknown") if robot_ok else "unknown",
        "links": {
            # 이 요청이 들어왔다는 것 자체가 PC↔서버 연결. 끊김 판정은 web 2.3
            "pc_pi1": "ok",
            "pi1_robot": link.link_state(),
            "pi1_pi2": "none",  # 판단 연결은 pi-hub 4.7
        },
        "sensors": {
            "scan": link.sensor_state("/scan"),
            "odom": link.sensor_state("/odom"),
            "camera": "none",  # 영상은 pi-hub 4.8·4.9
        },
    }


async def get_status(request: web.Request) -> web.Response:
    return web.json_response(build_status(request.app[LINK_KEY]))


def create_app(link: RobotLink) -> web.Application:
    app = web.Application()
    app[LINK_KEY] = link
    app.router.add_get("/api/status", get_status)

    async def lifecycle(app: web.Application):
        await link.start()
        yield
        await link.stop()

    app.cleanup_ctx.append(lifecycle)
    return app


def main() -> None:
    ap = argparse.ArgumentParser(description="stella_web 웹 API (규약 C)")
    ap.add_argument("--host", default="127.0.0.1",
                    help="[제안] 기본은 이 컴퓨터만. 파이1에서 PC가 접속하려면 0.0.0.0")
    ap.add_argument("--port", type=int, default=8080, help="[제안] 웹 포트")
    ap.add_argument("--robot-url", default="ws://127.0.0.1:9090",
                    help="[미정] 로봇 rosbridge 주소 (기본: 가짜 로봇)")
    ap.add_argument("--stale", type=float, default=1.0,
                    help="[제안] 로봇 값이 이 시간(초) 동안 안 오면 lost")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    link = RobotLink(url=args.robot_url, stale_s=args.stale)
    web.run_app(create_app(link), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
