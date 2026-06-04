"""Which technician should take an item, decided per item.

This step is scoped to one item over its feasible technicians, so it can
never distort the cross-item ranking. Continuity is a soft preference:
for a fragile relationship the familiar face outweighs the shorter drive.
"""

from __future__ import annotations

from conductor.contracts.inputs import (
    Board,
    RepairItem,
    TechnicianCapacity,
    WorkItemBase,
)
from conductor.contracts.outputs import TechnicianRecommendation

FRAGILE_TENURE_MONTHS = 12
"""Under a year in, the relationship is still being earned."""

_FRAGILE_CONTINUITY_BOOST = 2.0
"""Continuity weight multiplier when the customer relationship is fragile."""


def relationship_fragile(item: WorkItemBase) -> bool:
    """A new customer on a high-stakes ticket is a relationship at risk."""
    if not isinstance(item, RepairItem):
        return False
    return item.customer.tenure_months < FRAGILE_TENURE_MONTHS and (
        item.protected or item.customer.works_from_home
    )


def proximity_score(item: WorkItemBase, tech: TechnicianCapacity) -> float:
    """Closer is better, on a 0 to 1 scale. Unknown distance reads as far."""
    minutes = tech.distance_minutes.get(item.id)
    if minutes is None:
        return 0.0
    return max(0.0, 1.0 - minutes / 120.0)


def recommend_technician(
    item: WorkItemBase,
    feasible: tuple[TechnicianCapacity, ...],
    board: Board,
) -> TechnicianRecommendation | None:
    """Pick the best-fit technician among the feasible, deterministically."""
    if not feasible:
        return None
    weights = board.weights
    continuity_weight = weights.continuity_weight
    fragile = relationship_fragile(item)
    if fragile:
        continuity_weight *= _FRAGILE_CONTINUITY_BOOST

    best: tuple[float, str] | None = None
    best_tech: TechnicianCapacity | None = None
    best_continuity = 0.0
    for tech in feasible:
        continuity = 1.0 if tech.id == item.original_technician_id else 0.0
        fit = continuity_weight * continuity + weights.proximity_weight * proximity_score(
            item, tech
        )
        # Total order: higher fit wins, ties break on technician id.
        key = (-round(fit, 9), tech.id)
        if best is None or key < best:
            best = key
            best_tech = tech
            best_continuity = continuity

    assert best_tech is not None
    if best_continuity > 0:
        reason = (
            f"{best_tech.name} did the original install and continuity protects "
            "a fragile new relationship"
            if fragile
            else f"{best_tech.name} has history with this customer"
        )
    else:
        reason = f"{best_tech.name} is the best available fit"
    return TechnicianRecommendation(
        technician_id=best_tech.id,
        technician_name=best_tech.name,
        reason=reason,
        fit_score=round(-best[0], 6),
    )
