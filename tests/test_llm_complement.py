"""llm_gateway를 거친 LLM 보완 (#5)."""

import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from sor import llm_gateway
from sor.cli import main
from sor.llm_gateway import ENDPOINT_ENV, GatewayUnavailable

ROOT = Path(__file__).resolve().parent.parent
SOR = "## 7. 기타\n\n7.1 와이퍼는 빗물을 닦아야 한다.\n7.2 HVIL은 끊기면 안 된다.\n"


class FakeGateway:
    def __init__(self, answer: Callable[[str], str]) -> None:
        self.answer = answer
        self.prompts: list[str] = []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.answer(prompt)


def run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], gateway: FakeGateway
) -> dict[str, dict[str, object]]:
    sor = tmp_path / "sor.md"
    sor.write_text(SOR, encoding="utf-8")
    with llm_gateway.override(gateway):
        assert main([str(sor), "--json"]) == 0
    items: list[dict[str, object]] = json.loads(capsys.readouterr().out)
    return {str(i["id"]): i for i in items}


def test_llm_answer_classifies_no_target_group(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    items = run(tmp_path, capsys, FakeGateway(lambda _: "샤시: 와이퍼 구동부는 샤시 소관"))

    assert items["7.1"]["part"] == "샤시"
    assert items["7.1"]["basis"] == "LLM: 와이퍼 구동부는 샤시 소관"
    assert items["7.1"]["source"] == "llm"
    assert items["7.1"]["target"] is None


def test_prompt_contains_requirement_text_and_allowed_parts(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gateway = FakeGateway(lambda _: "샤시: 이유")
    run(tmp_path, capsys, gateway)

    [prompt] = gateway.prompts
    assert "와이퍼는 빗물을 닦아야 한다." in prompt
    for part in ("전장", "샤시", "파워트레인", "바디", "미분류"):
        assert part in prompt


def test_llm_answering_unclassified_stays_unclassified(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    items = run(tmp_path, capsys, FakeGateway(lambda _: "미분류: 판단 근거 부족"))

    assert items["7.1"]["part"] == "미분류"
    assert items["7.1"]["basis"] == "LLM: 판단 근거 부족"


def test_disallowed_answer_becomes_unclassified(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    items = run(tmp_path, capsys, FakeGateway(lambda _: "인테리어: 실내 부품"))

    assert items["7.1"]["part"] == "미분류"
    assert str(items["7.1"]["basis"]).startswith("LLM:")
    assert items["7.1"]["source"] == "llm"


def test_gateway_unavailable_leaves_unclassified_and_exits_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail(_: str) -> str:
        raise GatewayUnavailable("down")

    items = run(tmp_path, capsys, FakeGateway(fail))

    assert items["7.1"]["part"] == "미분류"
    assert items["7.1"]["basis"] == "LLM 사용 불가"


def test_rule_classified_group_does_not_call_gateway(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gateway = FakeGateway(lambda _: "샤시: 이유")
    items = run(tmp_path, capsys, gateway)

    assert items["7.2"]["part"] == "전장"
    assert items["7.2"]["source"] == "rule"
    assert len(gateway.prompts) == 1
    assert "HVIL" not in gateway.prompts[0]


def test_gateway_without_endpoint_env_is_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENDPOINT_ENV, raising=False)

    with pytest.raises(GatewayUnavailable):
        llm_gateway.complete("hello")


def test_cli_without_endpoint_env_marks_llm_unavailable(tmp_path: Path) -> None:
    sor = tmp_path / "sor.md"
    sor.write_text(SOR, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != ENDPOINT_ENV}

    proc = subprocess.run(
        [sys.executable, "-m", "sor.cli", str(sor), "--json"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env=env,
        check=False,
    )

    assert proc.returncode == 0
    items = {i["id"]: i for i in json.loads(proc.stdout)}
    assert items["7.1"]["part"] == "미분류"
    assert items["7.1"]["basis"] == "LLM 사용 불가"


def test_import_linter_forbids_direct_llm_calls_outside_gateway() -> None:
    config = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    check = (ROOT / "scripts" / "check.sh").read_text(encoding="utf-8")

    assert "[tool.importlinter]" in config
    assert "lint-imports" in check
