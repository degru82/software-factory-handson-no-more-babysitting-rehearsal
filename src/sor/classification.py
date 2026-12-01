"""묶음·분류: 대상 사전으로 요구사항의 대상을 정하고, 묶음과 파트를 배정한다.

ADR-0001의 1차 규칙 엔진. 용어는 GLOSSARY.md를 따른다.
"""

import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from importlib import resources
from itertools import count

from sor.segmentation import Requirement

UNCLASSIFIED = "미분류"
NO_TARGET_BASIS = "대상 없음"
RULE = "rule"


@dataclass(frozen=True)
class Target:
    name: str
    keywords: tuple[str, ...]
    part: str


@dataclass(frozen=True)
class Classified:
    id: str
    text: str
    group: str
    part: str
    target: str | None
    basis: str
    source: str


def load_dictionary() -> list[Target]:
    """패키지에 포함된 대상 사전을 읽는다. 파일 안의 순서가 우선순위다."""
    raw = tomllib.loads(resources.files("sor").joinpath("targets.toml").read_text("utf-8"))
    return [
        Target(name=t["name"], keywords=tuple(t["keywords"]), part=t["part"]) for t in raw["target"]
    ]


def _match(text: str, dictionary: Sequence[Target]) -> tuple[Target, str] | None:
    for target in dictionary:
        for keyword in target.keywords:
            if keyword in text:
                return target, keyword
    return None


def classify(requirements: Sequence[Requirement], dictionary: Sequence[Target]) -> list[Classified]:
    """요구사항마다 대상을 정하고 (섹션, 대상)으로 묶는다. 묶음 ID는 등장 순서대로 G-1, G-2…"""
    serial = count(1)
    group_ids: dict[tuple[str | None, str], str] = {}
    result: list[Classified] = []

    for req in requirements:
        hit = _match(req.text, dictionary)
        if hit is None:
            group = f"G-{next(serial)}"
            result.append(
                Classified(req.id, req.text, group, UNCLASSIFIED, None, NO_TARGET_BASIS, RULE)
            )
            continue
        target, keyword = hit
        key = (req.section, target.name)
        if key not in group_ids:
            group_ids[key] = f"G-{next(serial)}"
        basis = f'규칙: "{keyword}"→{target.part}'
        result.append(
            Classified(req.id, req.text, group_ids[key], target.part, target.name, basis, RULE)
        )
    return result
