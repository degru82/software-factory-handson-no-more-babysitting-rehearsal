#!/usr/bin/env bash
# 이 공장의 "완료 정의". 통과하면 맞고, 실패하면 틀렸다. 사람이 판단하지 않는다.
set -euo pipefail
cd "$(dirname "$0")/.."

uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run lint-imports
uv run pytest -q
