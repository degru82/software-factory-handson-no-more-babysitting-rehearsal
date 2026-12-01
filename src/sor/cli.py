"""sor CLI 진입점."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from sor.classification import classify, load_dictionary
from sor.segmentation import segment


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sor", description="SoR을 요구사항 단위로 분절한다.")
    parser.add_argument("sor_file", type=Path, help="SoR 파일 경로")
    parser.add_argument("--json", action="store_true", help="요구사항을 JSON 배열로 출력")
    args = parser.parse_args(argv)

    path: Path = args.sor_file
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"sor: 파일을 찾을 수 없습니다: {path}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError) as e:
        print(f"sor: 파일을 읽을 수 없습니다: {path} ({e})", file=sys.stderr)
        return 2

    requirements = segment(text)
    if not requirements:
        print(f"sor: 요구사항을 찾지 못했습니다: {path}", file=sys.stderr)
        return 1

    items = [asdict(c) for c in classify(requirements, load_dictionary())]
    print(json.dumps(items, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
