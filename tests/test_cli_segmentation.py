"""SoR 분절과 --json 출력 (#2). CLI 진입점 main(argv)만 검사한다."""

import json
from pathlib import Path

import pytest

from sor.cli import main

ROOT = Path(__file__).resolve().parent.parent
SOR_A = ROOT / "data" / "sor" / "sor_A.md"


def run_json(capsys: pytest.CaptureFixture[str], path: Path) -> tuple[int, list[dict[str, object]]]:
    code = main([str(path), "--json"])
    out = capsys.readouterr().out
    return code, json.loads(out)


def test_sor_a_yields_27_requirements_in_document_order(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, items = run_json(capsys, SOR_A)

    assert code == 0
    ids = [item["id"] for item in items]
    assert len(ids) == 27
    assert ids[:7] == ["2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "3.1"]
    assert ids[-1] == "6.3"
    assert {"id", "text", "group", "part"} <= items[0].keys()
    assert items[0]["id"] == "2.1"
    assert items[0]["text"] == "구동 모터의 최대 출력은 160kW 이상이어야 한다."


def test_header_section_titles_and_comments_are_not_requirements(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sor = tmp_path / "sor.md"
    sor.write_text(
        "<!-- 1.1 주석 안의 번호는 요구사항이 아니다 -->\n"
        "# SoR-X: 제목\n"
        "\n"
        "- 발행: 어딘가\n"
        "- 문서 번호: X-0001 Rev.0\n"
        "\n"
        "## 7. 섹션 제목\n"
        "\n"
        "7.1 첫 요구사항.\n",
        encoding="utf-8",
    )

    code, items = run_json(capsys, sor)

    assert code == 0
    assert [(i["id"], i["text"]) for i in items] == [("7.1", "첫 요구사항.")]


def test_unnumbered_continuation_lines_join_previous_requirement(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sor = tmp_path / "sor.md"
    sor.write_text(
        "## 2. 섹션\n\n2.1 첫 줄\n이어지는 줄\n\n2.2 다음 요구사항\n",
        encoding="utf-8",
    )

    _, items = run_json(capsys, sor)

    assert [(i["id"], i["text"]) for i in items] == [
        ("2.1", "첫 줄 이어지는 줄"),
        ("2.2", "다음 요구사항"),
    ]


def test_missing_file_exits_2_with_stderr_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main([str(tmp_path / "없음.md"), "--json"])

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert captured.err.strip() != ""


def test_file_without_requirements_exits_1_with_stderr_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sor = tmp_path / "empty.md"
    sor.write_text("# 제목만 있는 SoR\n\n## 2. 빈 섹션\n", encoding="utf-8")

    code = main([str(sor), "--json"])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err.strip() != ""


def test_unreadable_path_exits_2_with_stderr_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main([str(tmp_path), "--json"])

    captured = capsys.readouterr()
    assert code == 2
    assert captured.err.strip() != ""
