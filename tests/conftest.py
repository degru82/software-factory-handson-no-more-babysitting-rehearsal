import pytest

from sor.llm_gateway import ENDPOINT_ENV


@pytest.fixture(autouse=True)
def _no_real_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    """테스트는 실제 LLM 엔드포인트를 부르지 않는다."""
    monkeypatch.delenv(ENDPOINT_ENV, raising=False)
