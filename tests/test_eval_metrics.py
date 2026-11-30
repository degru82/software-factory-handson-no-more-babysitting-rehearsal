"""평가 코드도 코드다. 평가가 틀리면 아침 PR의 '증거'가 거짓말이 된다."""

from evals.metrics import Label, score

GOLD = {
    "1": Label(group="A", part="전장"),
    "2": Label(group="A", part="전장"),
    "3": Label(group="B", part="바디"),
}


def test_perfect_prediction_scores_one() -> None:
    pred = {
        "1": Label(group="x", part="전장"),
        "2": Label(group="x", part="전장"),
        "3": Label(group="y", part="바디"),
    }
    s = score(GOLD, pred)
    assert s.part_accuracy == 1.0
    assert s.group_f1 == 1.0


def test_group_ids_are_compared_by_pairs_not_names() -> None:
    pred = {
        "1": Label(group="B", part=None),
        "2": Label(group="B", part=None),
        "3": Label(group="A", part=None),
    }
    assert score(GOLD, pred).group_f1 == 1.0


def test_missing_parts_and_groups_score_zero() -> None:
    pred = {rid: Label(group=None, part=None) for rid in GOLD}
    s = score(GOLD, pred)
    assert s.found == 3
    assert s.part_accuracy == 0.0
    assert s.group_f1 == 0.0


def test_over_merging_hurts_precision() -> None:
    pred = {rid: Label(group="all", part=g.part) for rid, g in GOLD.items()}
    s = score(GOLD, pred)
    assert s.group_recall == 1.0
    assert s.group_precision < 1.0
