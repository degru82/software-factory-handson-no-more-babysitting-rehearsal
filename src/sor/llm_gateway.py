"""LLM과 통신하는 유일한 모듈 (ADR-0002).

인터페이스는 "프롬프트 문자열 → 응답 문자열" 하나다. 엔드포인트는 환경 변수로 받는다.
엔드포인트는 `{"prompt": ...}` JSON을 POST로 받아 `{"text": ...}` JSON으로 답한다고 가정한다.
운영 환경(폐쇄망)이 바뀌면 이 모듈만 고친다.
"""

import json
import os
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from contextlib import contextmanager

ENDPOINT_ENV = "SOR_LLM_ENDPOINT"
TIMEOUT_SECONDS = 30.0

Gateway = Callable[[str], str]


class GatewayUnavailable(Exception):
    """게이트웨이가 설정되지 않았거나 호출에 실패했다."""


def complete(prompt: str) -> str:
    """환경 변수의 엔드포인트로 프롬프트를 보내고 응답 문자열을 돌려준다."""
    endpoint = os.environ.get(ENDPOINT_ENV)
    if not endpoint:
        raise GatewayUnavailable(f"{ENDPOINT_ENV}가 설정되지 않았습니다")
    request = urllib.request.Request(
        endpoint,
        data=json.dumps({"prompt": prompt}, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise GatewayUnavailable(str(e)) from e
    text = body.get("text") if isinstance(body, dict) else None
    if not isinstance(text, str):
        raise GatewayUnavailable("응답에 text 문자열이 없습니다")
    return text


_override: Gateway | None = None


def get() -> Gateway:
    """현재 게이트웨이. 테스트가 끼운 가짜가 있으면 그것을 돌려준다."""
    return _override or complete


@contextmanager
def override(gateway: Gateway) -> Iterator[None]:
    """테스트용 주입 지점: 블록 안에서 `get()`이 가짜 게이트웨이를 돌려준다."""
    global _override
    previous, _override = _override, gateway
    try:
        yield
    finally:
        _override = previous
