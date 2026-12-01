"""분절: SoR을 요구사항 단위로 나눈다. 용어는 GLOSSARY.md를 따른다."""

import re
from dataclasses import dataclass

_SECTION = re.compile(r"^##\s+(\d+)\.\s")
_REQUIREMENT = re.compile(r"^(\d+\.\d+)\s+(.*)$")
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)


@dataclass(frozen=True)
class Requirement:
    id: str
    text: str
    section: str | None


def segment(sor: str) -> list[Requirement]:
    """SoR 본문을 요구사항 목록으로 분절한다. 등장 순서를 유지한다."""
    requirements: list[Requirement] = []
    section: str | None = None
    current: tuple[str, list[str], str | None] | None = None

    def flush() -> None:
        if current is not None:
            rid, lines, sec = current
            requirements.append(Requirement(id=rid, text=" ".join(lines), section=sec))

    for raw in _HTML_COMMENT.sub("", sor).splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            flush()
            current = None
            m = _SECTION.match(line)
            section = m.group(1) if m else None
            continue
        m = _REQUIREMENT.match(line)
        if m:
            flush()
            current = (m.group(1), [m.group(2).strip()], section)
        elif current is not None:
            current[1].append(line)
    flush()
    return requirements
