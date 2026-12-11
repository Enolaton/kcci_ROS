"""stella_web: 서버(파이1) 웹 API (규약 C).

- web 2.1 `GET /api/status`: 로봇 값은 RobotLink(규약 A)에서 읽고, 판단(규약 B)·카메라는
  아직 연결하지 않아 비어 있는 값으로 보낸다.
- web 2.2 토큰 인증: `/api/` 요청은 `Authorization: Bearer <토큰>`이 맞아야 하고, 아니면 `401`.
  토큰은 환경 변수 `STELLA_WEB_TOKEN` [제안]에서만 읽는다.
`POST /api/auto`(2.3), `POST /api/estop`(2.5)은 다음 작업이다.

실행 (저장소 루트에서, 가짜 로봇을 먼저 띄운 뒤):
    STELLA_WEB_TOKEN=<토큰> python web/api/stella_web.py --robot-url ws://127.0.0.1:9090
"""
from __future__ import annotations

import argparse
import hmac
import logging
import os
import sys
from pathlib import Path
from typing import Optional

from aiohttp import web

sys.path.insert(0, str(Path(__file__).resolve().parent))
from robot_link import RobotLink  # noqa: E402

log = logging.getLogger("stella_web")

LINK_KEY = web.AppKey("robot_link", RobotLink)
TOKEN_ENV = "STELLA_WEB_TOKEN"  # [제안] 환경 변수 이름


def error(status: int, reason: str) -> web.Response:
    """[제안] 오류 응답 본문 {"error": "<짧은 이유>"}"""
    return web.json_response({"error": reason}, status=status)


def auth_middleware(token: str):
    """규약 C-1: `/api/` 요청에 `Authorization: Bearer <토큰>` 확인. 없거나 틀리면 401.

    [미정] 화면 파일(HTML)은 브라우저가 처음 열 때 헤더를 붙일 수 없어 `/api/`에만 적용한다 (web 1.3에서 정함).
    """
    expected = token.encode()

    @web.middleware
    async def mw(request: web.Request, handler):
        if request.path.startswith("/api/"):
            scheme, _, given = request.headers.get("Authorization", "").partition(" ")
            if scheme != "Bearer" or not hmac.compare_digest(given.strip().encode(), expected):
                return error(401, "unauthorized")
        return await handler(request)
    return mw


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


def create_app(link: RobotLink, token: Optional[str]) -> web.Application:
    """token이 None이면 인증 없이 연다 (시험·로컬 확인용 `--no-auth`)."""
    app = web.Application(middlewares=[auth_middleware(token)] if token else [])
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
    ap.add_argument("--no-auth", action="store_true",
                    help="[제안] 토큰 인증 끄기. 이 컴퓨터에서 시험할 때만 쓴다")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    token = os.environ.get(TOKEN_ENV, "").strip() or None
    if args.no_auth:
        log.warning("토큰 인증 꺼짐 (--no-auth). 다른 기기에서 접속할 수 있는 곳에서는 쓰지 말 것")
        token = None
    elif token is None:
        # [제안] 인증 없이 열리는 사고를 막기 위해 토큰이 없으면 시작하지 않는다
        sys.exit(f"환경 변수 {TOKEN_ENV}이(가) 없습니다. 토큰을 설정하거나 시험용이면 --no-auth를 쓰세요.")
    link = RobotLink(url=args.robot_url, stale_s=args.stale)
    web.run_app(create_app(link, token), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
