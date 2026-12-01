"""대상 사전으로 묶고 규칙으로 분류 (#3)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from sor.classification import Target, classify, load_dictionary
from sor.cli import main
from sor.segmentation import segment

ROOT = Path(__file__).resolve().parent.parent
SOR_A = ROOT / "data" / "sor" / "sor_A.md"
GOLDEN_A = ROOT / "evals" / "golden" / "sor_A.json"


def run_json(capsys: pytest.CaptureFixture[str], path: Path) -> list[dict[str, object]]:
    assert main([str(path), "--json"]) == 0
    items: list[dict[str, object]] = json.loads(capsys.readouterr().out)
    return items


def by_id(items: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    return {str(i["id"]): i for i in items}


def test_sor_a_groups_and_parts_match_golden_set(capsys: pytest.CaptureFixture[str]) -> None:
    items = by_id(run_json(capsys, SOR_A))
    golden: dict[str, dict[str, str]] = json.loads(GOLDEN_A.read_text(encoding="utf-8"))[
        "requirements"
    ]

    assert {rid: i["part"] for rid, i in items.items()} == {
        rid: g["part"] for rid, g in golden.items()
    }
    # 묶음 ID 이름은 다르지만 같은 묶음 관계가 정확히 일치해야 한다.
    for a in golden:
        for b in golden:
            same_gold = golden[a]["group"] == golden[b]["group"]
            assert (items[a]["group"] == items[b]["group"]) == same_gold, (a, b)


def test_trap_requirements(capsys: pytest.CaptureFixture[str]) -> None:
    items = by_id(run_json(capsys, SOR_A))

    assert items["4.5"]["part"] == "바디"
    assert items["4.6"]["part"] == "바디"
    assert {items[f"5.{n}"]["part"] for n in range(1, 7)} == {"샤시", "바디", "전장"}
    assert {items[f"6.{n}"]["part"] for n in range(1, 4)} == {"미분류"}
    assert items["6.1"]["group"] == items["6.3"]["group"]
    assert items["3.5"]["group"] != items["5.6"]["group"]
    assert items["3.6"]["group"] != items["2.1"]["group"]
    assert items["3.6"]["target"] == "모터 온도 센서"


def test_target_is_first_dictionary_match_not_sentence_subject(
    capsys: pytest.CaptureFixture[str],
) -> None:
    items = by_id(run_json(capsys, SOR_A))

    assert items["2.5"]["target"] == "인버터 냉각"
    assert items["3.2"]["target"] == "HVIL"
    assert items["4.5"]["target"] == "차체 체결·마운팅"


def test_matched_requirement_has_rule_basis(capsys: pytest.CaptureFixture[str]) -> None:
    item = by_id(run_json(capsys, SOR_A))["3.2"]

    assert item["group"] is not None and str(item["group"]).startswith("G-")
    assert item["part"] == "전장"
    assert item["basis"] == '규칙: "HVIL"→전장'
    assert item["source"] == "rule"


def test_group_ids_follow_order_of_appearance(capsys: pytest.CaptureFixture[str]) -> None:
    items = run_json(capsys, SOR_A)

    seen: list[object] = []
    for i in items:
        if i["group"] not in seen:
            seen.append(i["group"])
    assert seen == [f"G-{n}" for n in range(1, len(seen) + 1)]


def test_unknown_targets_each_form_own_unclassified_group(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sor = tmp_path / "sor.md"
    sor.write_text(
        "## 7. 기타\n\n7.1 와이퍼는 빗물을 닦아야 한다.\n7.2 와이퍼는 조용해야 한다.\n",
        encoding="utf-8",
    )

    items = run_json(capsys, sor)

    assert [(i["group"], i["part"], i["target"], i["basis"]) for i in items] == [
        ("G-1", "미분류", None, "LLM 사용 불가"),
        ("G-2", "미분류", None, "LLM 사용 불가"),
    ]
    rule_only = classify(segment(sor.read_text(encoding="utf-8")), load_dictionary())
    assert [c.basis for c in rule_only] == ["대상 없음", "대상 없음"]


def test_output_is_deterministic() -> None:
    def run() -> str:
        return subprocess.run(
            [sys.executable, "-m", "sor.cli", str(SOR_A), "--json"],
            capture_output=True,
            text=True,
            check=True,
            cwd=ROOT,
        ).stdout

    assert run() == run()


def test_adding_one_dictionary_entry_classifies_new_target() -> None:
    reqs = segment("## 7. 기타\n\n7.1 와이퍼는 빗물을 닦아야 한다.\n")
    dictionary = load_dictionary()

    before = classify(reqs, dictionary)
    after = classify(reqs, [*dictionary, Target(name="와이퍼", keywords=("와이퍼",), part="바디")])

    assert before[0].part == "미분류"
    assert after[0].target == "와이퍼"
    assert after[0].part == "바디"
    assert after[0].basis == '규칙: "와이퍼"→바디'


def test_dictionary_order_is_priority() -> None:
    reqs = segment("## 1. X\n\n1.1 모터 온도 센서는 정확해야 한다.\n")
    general = Target(name="모터", keywords=("모터",), part="파워트레인")
    specific = Target(name="온도 센서", keywords=("온도 센서",), part="전장")

    assert classify(reqs, [specific, general])[0].target == "온도 센서"
    assert classify(reqs, [general, specific])[0].target == "모터"
