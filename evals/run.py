"""골든셋 평가 실행기.

사용법:
    uv run python -m evals.run                       # 기본: data/sor/sor_A.md
    uv run python -m evals.run data/sor/sor_A.md

예측은 `sor <SoR 파일> --json` 출력에서 읽는다. 기대하는 출력 형식:

    [
      {"id": "3.1", "text": "...", "group": "G-1", "part": "전장"},
      ...
    ]

`group`, `part`가 아직 없으면(초기 티켓 단계) 해당 지표는 0으로 계산된다.
CLI가 아직 동작하지 않으면 baseline N/A를 출력하고 정상 종료한다.
"""

import json
import subprocess
import sys
from pathlib import Path

from evals.metrics import Label, Score, score

ROOT = Path(__file__).resolve().parent.parent
GOLDEN_DIR = ROOT / "evals" / "golden"


def load_golden(sor_path: Path) -> dict[str, Label]:
    raw = json.loads((GOLDEN_DIR / f"{sor_path.stem}.json").read_text(encoding="utf-8"))
    reqs: dict[str, dict[str, str]] = raw["requirements"]
    return {rid: Label(group=v["group"], part=v["part"]) for rid, v in reqs.items()}


def load_prediction(sor_path: Path) -> dict[str, Label] | None:
    proc = subprocess.run(
        [sys.executable, "-m", "sor.cli", str(sor_path), "--json"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        check=False,
    )
    if proc.returncode != 0:
        return None
    try:
        items = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None
    if not isinstance(items, list):
        return None
    pred: dict[str, Label] = {}
    for item in items:
        if isinstance(item, dict) and "id" in item:
            pred[str(item["id"])] = Label(group=item.get("group"), part=item.get("part"))
    return pred


def report(name: str, s: Score) -> str:
    return "\n".join(
        [
            f"[{name}] 요구사항 {s.found}/{s.total}개 인식",
            f"  분류 정확도      : {s.part_accuracy:.2f}",
            f"  묶음 일치율 (F1) : {s.group_f1:.2f}"
            f"  (precision {s.group_precision:.2f}, recall {s.group_recall:.2f})",
        ]
    )


def main(argv: list[str]) -> int:
    sor_path = Path(argv[0]) if argv else ROOT / "data" / "sor" / "sor_A.md"
    gold = load_golden(sor_path)
    pred = load_prediction(sor_path)
    if pred is None:
        print(f"[{sor_path.stem}] baseline: N/A (아직 예측을 내는 CLI가 없습니다)")
        return 0
    print(report(sor_path.stem, score(gold, pred)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
