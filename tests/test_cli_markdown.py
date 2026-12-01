"""사람이 보는 마크다운 출력 (#4). CLI 진입점 main(argv)만 검사한다."""

import json
import re
from pathlib import Path

import pytest

from sor.cli import main

ROOT = Path(__file__).resolve().parent.parent
SOR_A = ROOT / "data" / "sor" / "sor_A.md"

PART_HEADING = re.compile(r"^## (\S+) \((\d+)묶음, (\d+)건\)$")
GROUP_LINE = re.compile(r"^- \[(G-\d+)\] (.+) — (.+) \| 근거: (.+)$")


def run(capsys: pytest.CaptureFixture[str], *args: str) -> str:
    assert main(list(args)) == 0
    return capsys.readouterr().out


def json_items(capsys: pytest.CaptureFixture[str], path: Path) -> list[dict[str, str]]:
    items: list[dict[str, str]] = json.loads(run(capsys, str(path), "--json"))
    return items


def headings(md: str) -> list[tuple[str, int, int]]:
    result = []
    for line in md.splitlines():
        m = PART_HEADING.match(line)
        if m:
            result.append((m.group(1), int(m.group(2)), int(m.group(3))))
    return result


def test_sor_a_parts_in_fixed_order_starting_with_unclassified(
    capsys: pytest.CaptureFixture[str],
) -> None:
    md = run(capsys, str(SOR_A))

    assert [h[0] for h in headings(md)] == ["미분류", "파워트레인", "전장", "샤시", "바디"]


def test_part_heading_counts_match_classification(capsys: pytest.CaptureFixture[str]) -> None:
    items = json_items(capsys, SOR_A)
    md = run(capsys, str(SOR_A))

    for part, n_groups, n_reqs in headings(md):
        in_part = [i for i in items if i["part"] == part]
        assert n_reqs == len(in_part), part
        assert n_groups == len({i["group"] for i in in_part}), part


def test_every_group_line_has_basis_and_lists_its_requirement_ids(
    capsys: pytest.CaptureFixture[str],
) -> None:
    items = json_items(capsys, SOR_A)
    md = run(capsys, str(SOR_A))

    lines = [line for line in md.splitlines() if line.startswith("- [")]
    assert len(lines) == len({i["group"] for i in items})
    for line in lines:
        m = GROUP_LINE.match(line)
        assert m, line
        group, _, ids, basis = m.groups()
        assert ids.split(", ") == [i["id"] for i in items if i["group"] == group]
        assert basis.startswith(("규칙", "LLM")), line


def test_empty_parts_are_omitted(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sor = tmp_path / "sor.md"
    sor.write_text("## 2. 구동\n\n2.1 구동 모터의 최대 출력은 160kW 이상이어야 한다.\n")

    md = run(capsys, str(sor))

    assert [h[0] for h in headings(md)] == ["파워트레인"]


def test_requirement_without_target_is_unclassified_when_llm_unavailable(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sor = tmp_path / "sor.md"
    sor.write_text("## 9. 기타\n\n9.1 어느 사전에도 없는 문장이다.\n")

    md = run(capsys, str(sor))

    assert headings(md) == [("미분류", 1, 1)]
    m = GROUP_LINE.match(next(li for li in md.splitlines() if li.startswith("- [")))
    assert m
    assert m.group(4) == "LLM 사용 불가"


def test_requirement_text_only_with_verbose(capsys: pytest.CaptureFixture[str]) -> None:
    items = json_items(capsys, SOR_A)
    plain = run(capsys, str(SOR_A))
    verbose = run(capsys, str(SOR_A), "-v")

    for item in items:
        assert item["text"] not in plain
    for item in items:
        assert f"  - {item['id']} {item['text']}" in verbose.splitlines()


def test_verbose_texts_are_nested_under_their_group(capsys: pytest.CaptureFixture[str]) -> None:
    items = json_items(capsys, SOR_A)
    verbose = run(capsys, str(SOR_A), "-v")

    group_of = {i["id"]: i["group"] for i in items}
    current: str | None = None
    for line in verbose.splitlines():
        m = GROUP_LINE.match(line)
        if m:
            current = m.group(1)
        elif line.startswith("  - "):
            rid = line[4:].split(" ", 1)[0]
            assert group_of[rid] == current, line


def test_json_output_ignores_verbose(capsys: pytest.CaptureFixture[str]) -> None:
    plain = run(capsys, str(SOR_A), "--json")
    verbose = run(capsys, str(SOR_A), "--json", "-v")

    assert plain == verbose
