"""LLM 보완: 규칙이 대상을 찾지 못한 묶음만 LLM이 파트를 정한다 (ADR-0001).

LLM 호출은 반드시 `llm_gateway`를 거친다 (ADR-0002).
"""

from collections.abc import Sequence
from dataclasses import replace

from sor.classification import NO_TARGET_BASIS, UNCLASSIFIED, Classified
from sor.llm_gateway import Gateway, GatewayUnavailable

LLM = "llm"
ALLOWED_PARTS = ("전장", "샤시", "파워트레인", "바디", UNCLASSIFIED)
UNAVAILABLE_BASIS = "LLM 사용 불가"

_PROMPT = """\
다음 요구사항을 담당할 파트를 하나 고르시오.
허용 파트: {parts}
어느 파트에도 속하지 않거나 판단할 수 없으면 "{unclassified}"를 고르시오.
답은 한 줄로 "<파트>: <짧은 이유>" 형식으로만 쓰시오.

요구사항:
{text}
"""


def build_prompt(texts: Sequence[str]) -> str:
    return _PROMPT.format(
        parts=", ".join(ALLOWED_PARTS),
        unclassified=UNCLASSIFIED,
        text="\n".join(texts),
    )


def parse_answer(answer: str) -> tuple[str, str]:
    """응답 "<파트>: <이유>"를 읽는다. 허용 파트가 아니면 미분류로 둔다."""
    line = answer.strip().splitlines()[0] if answer.strip() else ""
    part, _, reason = line.partition(":")
    part, reason = part.strip(), reason.strip()
    if part not in ALLOWED_PARTS:
        return UNCLASSIFIED, f"허용 외 응답 {line!r}"
    return part, reason


def complement(items: Sequence[Classified], gateway: Gateway) -> list[Classified]:
    """근거가 "대상 없음"인 묶음만 게이트웨이에 물어 파트를 정한다.

    게이트웨이를 쓸 수 없으면 그 묶음(과 이후 묶음)은 미분류, 근거 "LLM 사용 불가".
    """
    groups: dict[str, list[Classified]] = {}
    for item in items:
        if item.basis == NO_TARGET_BASIS:
            groups.setdefault(item.group, []).append(item)

    decided: dict[str, tuple[str, str]] = {}
    available = True
    for group, members in groups.items():
        if available:
            try:
                part, reason = parse_answer(gateway(build_prompt([m.text for m in members])))
                decided[group] = (part, f"LLM: {reason}")
                continue
            except GatewayUnavailable:
                available = False
        decided[group] = (UNCLASSIFIED, UNAVAILABLE_BASIS)

    return [
        replace(item, part=decided[item.group][0], basis=decided[item.group][1], source=LLM)
        if item.group in decided
        else item
        for item in items
    ]
