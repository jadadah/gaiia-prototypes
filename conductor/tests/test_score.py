import math
from datetime import datetime
from decimal import Decimal

from conductor.contracts.inputs import Board, OperatorWeights
from conductor.contracts.outputs import Confidence, ValueAtRisk
from conductor.scorer.score import priority_score


def make_var(point: str) -> ValueAtRisk:
    return ValueAtRisk(
        low=Decimal(point),
        point=Decimal(point),
        high=Decimal(point),
        confidence=Confidence.HIGH,
        basis="test",
    )


def make_board(**weight_overrides) -> Board:
    return Board(
        id="b",
        now=datetime(2026, 6, 2, 7),
        work_items=(),
        technicians=(),
        weights=OperatorWeights(**weight_overrides),
    )


def test_dollars_lead_the_score():
    board = make_board()
    low, _ = priority_score(make_var("60"), 0.0, 0.0, 0.0, board)
    mid, _ = priority_score(make_var("900"), 0.0, 0.0, 0.0, board)
    high, _ = priority_score(make_var("310000"), 0.0, 0.0, 0.0, board)
    assert low < mid < high
    assert math.isclose(high, math.log1p(310000), abs_tol=1e-6)


def test_soft_factors_cannot_overturn_a_real_dollar_gap():
    """Max soft swing stays under one e-fold of value at risk."""
    board = make_board()
    weights = board.weights
    max_soft = weights.continuity_weight + weights.focus_weight
    assert max_soft < 1.0
    poorer, _ = priority_score(make_var("300"), 0.0, 1.0, 1.0, board)
    richer, _ = priority_score(make_var("900"), 0.0, 0.0, 0.0, board)
    assert richer > poorer


def test_pressure_can_break_ties_within_a_dollar_band():
    board = make_board()
    calm, _ = priority_score(make_var("900"), 0.0, 0.0, 0.0, board)
    urgent, _ = priority_score(make_var("900"), 1.0, 0.0, 0.0, board)
    assert urgent > calm


def test_factor_breakdown_sums_to_the_score():
    board = make_board()
    score, factors = priority_score(make_var("900"), 0.7, 1.0, 1.0, board)
    assert math.isclose(score, sum(f.contribution for f in factors), abs_tol=1e-5)
    assert {f.factor for f in factors} == {
        "value_at_risk",
        "deadline_pressure",
        "relationship_continuity",
        "operator_focus",
    }


def test_weights_are_tunable_per_operator():
    heavy_focus, _ = priority_score(
        make_var("900"), 0.0, 0.0, 1.0, make_board(focus_weight=0.9)
    )
    light_focus, _ = priority_score(
        make_var("900"), 0.0, 0.0, 1.0, make_board(focus_weight=0.1)
    )
    assert heavy_focus > light_focus
