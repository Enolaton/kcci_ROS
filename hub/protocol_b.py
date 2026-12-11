"""판단 클라이언트와 가짜 서버가 공유하는 규약 B JSON 메시지 검사."""

import json
import math

VERSION = "B-0.1"


def finite_number(value):
    return type(value) in (int, float) and -math.inf < value < math.inf


def decode_message(raw):
    """형식과 공통 필드를 검사해 JSON 객체 또는 None을 반환한다."""
    try:
        msg = json.loads(raw)
    except (ValueError, TypeError):
        return None
    if not isinstance(msg, dict) or not isinstance(msg.get("type"), str):
        return None
    seq = msg.get("seq")
    if type(seq) is not int or seq < 0 or not finite_number(msg.get("t")):
        return None
    return msg


def is_hello(msg, role):
    return (
        msg is not None
        and msg["type"] == "hello"
        and msg.get("role") == role
        and isinstance(msg.get("version"), str)
    )
