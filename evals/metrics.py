"""평가 지표.

예측과 정답은 모두 `요구사항 ID -> Label` 매핑이다.

- 분류 정확도: 정답 요구사항 중 파트를 맞힌 비율.
- 묶음 일치율: 묶음 ID는 예측과 정답이 서로 다른 이름을 쓰므로 ID를 직접 비교하지 않는다.
  대신 요구사항 쌍(pair)마다 "같은 묶음인가"를 비교해 pairwise F1을 계산한다.
"""

from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Label:
    group: str | None
    part: str | None


@dataclass(frozen=True)
class Score:
    total: int
    found: int
    part_accuracy: float
    group_precision: float
    group_recall: float
    group_f1: float


def part_accuracy(gold: dict[str, Label], pred: dict[str, Label]) -> float:
    if not gold:
        return 0.0
    hits = sum(1 for rid, g in gold.items() if rid in pred and pred[rid].part == g.part)
    return hits / len(gold)


def _same_group_pairs(labels: dict[str, Label], ids: list[str]) -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()
    for a, b in combinations(sorted(ids), 2):
        ga, gb = labels[a].group, labels[b].group
        if ga is not None and ga == gb:
            pairs.add((a, b))
    return pairs


def group_pairwise(gold: dict[str, Label], pred: dict[str, Label]) -> tuple[float, float, float]:
    """정답과 예측에 모두 있는 요구사항만 대상으로 pairwise precision / recall / F1."""
    common = [rid for rid in gold if rid in pred]
    gold_pairs = _same_group_pairs(gold, common)
    pred_pairs = _same_group_pairs(pred, common)
    if not gold_pairs and not pred_pairs:
        return (0.0, 0.0, 0.0)
    tp = len(gold_pairs & pred_pairs)
    precision = tp / len(pred_pairs) if pred_pairs else 0.0
    recall = tp / len(gold_pairs) if gold_pairs else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return (precision, recall, f1)


def score(gold: dict[str, Label], pred: dict[str, Label]) -> Score:
    precision, recall, f1 = group_pairwise(gold, pred)
    return Score(
        total=len(gold),
        found=sum(1 for rid in gold if rid in pred),
        part_accuracy=part_accuracy(gold, pred),
        group_precision=precision,
        group_recall=recall,
        group_f1=f1,
    )
