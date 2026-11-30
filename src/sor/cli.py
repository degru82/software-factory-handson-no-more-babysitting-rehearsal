"""sor CLI 진입점. Day 0에는 아무 기능도 없다. 기능은 티켓으로 추가된다."""

import sys


def main(argv: list[str] | None = None) -> int:
    print("sor: 아직 구현된 기능이 없습니다.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
