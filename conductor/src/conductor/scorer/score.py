"""The priority score: dollars lead, pressure pushes, soft factors shape.

    priority = ln(1 + value_at_risk)
             + pressure_weight * deadline_pressure
             + continuity_weight * continuity
             + focus_weight * focus

Log dollars keep a $60 slip, a $900 churn risk and a $310,000 draw on one
stable scale: the big number still wins clearly without numerically
crushing everything beneath it. The soft terms are bounded well under one
e-fold of dollars, so they shape the order inside a dollar band but can
never overturn a real dollar gap. Hard constraints are not in this sum;
they filter before anything is scored.
"""

from __future__ import annotations

import math

from conductor.contracts.inputs import Board, WorkItemBase
from conductor.contracts.outputs import FactorContribution, ValueAtRisk


def continuity_signal(item: WorkItemBase, feasible_ids: tuple[str, ...]) -> float:
    """One when the technician with history on this work is available."""
    if item.original_technician_id is None:
        return 0.0
    return 1.0 if item.original_technician_id in feasible_ids else 0.0


def focus_signal(item: WorkItemBase, board: Board) -> float:
    """One when the item carries a tag the operator is leaning into."""
    if not board.weights.focus_tags:
        return 0.0
    return 1.0 if item.tags & board.weights.focus_tags else 0.0


def priority_score(
    var: ValueAtRisk,
    pressure: float,
    continuity: float,
    focus: float,
    board: Board,
) -> tuple[float, tuple[FactorContribution, ...]]:
    """The score and its auditable factor breakdown, computed together."""
    weights = board.weights
    var_term = math.log1p(float(var.point))
    pressure_term = weights.pressure_weight * pressure
    continuity_term = weights.continuity_weight * continuity
    focus_term = weights.focus_weight * focus
    score = round(var_term + pressure_term + continuity_term + focus_term, 6)
    factors = (
        FactorContribution(
            factor="value_at_risk",
            raw=float(var.point),
            weight=1.0,
            contribution=round(var_term, 6),
        ),
        FactorContribution(
            factor="deadline_pressure",
            raw=round(pressure, 6),
            weight=weights.pressure_weight,
            contribution=round(pressure_term, 6),
        ),
        FactorContribution(
            factor="relationship_continuity",
            raw=continuity,
            weight=weights.continuity_weight,
            contribution=round(continuity_term, 6),
        ),
        FactorContribution(
            factor="operator_focus",
            raw=focus,
            weight=weights.focus_weight,
            contribution=round(focus_term, 6),
        ),
    )
    return score, factors
