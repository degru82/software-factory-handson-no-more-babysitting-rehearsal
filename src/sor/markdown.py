"""사람이 검토하는 마크다운 출력. 용어는 GLOSSARY.md를 따른다."""

from collections.abc import Sequence

from sor.classification import RULE, UNCLASSIFIED, Classified

# 검토자가 먼저 봐야 하는 미분류가 맨 앞이다.
PART_ORDER = (UNCLASSIFIED, "파워트레인", "전장", "샤시", "바디")
_SOURCE_LABEL = {RULE: "규칙", "llm": "LLM"}
_NO_TARGET = "(대상 없음)"


def _basis(item: Classified) -> str:
    """근거에 출처(규칙/LLM)가 드러나도록 한다."""
    label = _SOURCE_LABEL.get(item.source, item.source)
    return item.basis if item.basis.startswith(label) else f"{label}: {item.basis}"


def render(items: Sequence[Classified], verbose: bool = False) -> str:
    """분류 결과를 파트 → 묶음 순으로 렌더링한다. 비어 있는 파트는 생략한다."""
    groups: dict[str, list[Classified]] = {}
    for item in items:
        groups.setdefault(item.group, []).append(item)

    extra = sorted({i.part for i in items} - set(PART_ORDER))
    lines: list[str] = []
    for part in (*PART_ORDER, *extra):
        in_part = [g for g in groups.values() if g[0].part == part]
        if not in_part:
            continue
        n_reqs = sum(len(g) for g in in_part)
        if lines:
            lines.append("")
        lines.append(f"## {part} ({len(in_part)}묶음, {n_reqs}건)")
        lines.append("")
        for members in in_part:
            head = members[0]
            ids = ", ".join(m.id for m in members)
            target = head.target or _NO_TARGET
            lines.append(f"- [{head.group}] {target} — {ids} | 근거: {_basis(head)}")
            if verbose:
                lines.extend(f"  - {m.id} {m.text}" for m in members)
    return "\n".join(lines)
