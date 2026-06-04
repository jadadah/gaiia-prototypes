"""Value at risk per work type, the lead factor of every score.

Each function returns a ValueAtRisk with a range and a confidence. The
point estimate feeds the score; the range and confidence ride along for
the record and the explanation, never reweighting the ranking.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from conductor.contracts.inputs import (
    BuildoutItem,
    BusinessCommitment,
    InstallItem,
    RepairItem,
)
from conductor.contracts.outputs import Confidence, ValueAtRisk

_CENT = Decimal("0.01")


def _dollars(value: Decimal | float) -> Decimal:
    return Decimal(value).quantize(_CENT, rounding=ROUND_HALF_UP)


def repair_value_at_risk(item: RepairItem) -> ValueAtRisk:
    """Churn-risk uplift times customer lifetime value."""
    ltv = item.customer.lifetime_value
    low = _dollars(ltv * Decimal(str(item.churn_uplift_low)))
    point = _dollars(ltv * Decimal(str(item.churn_uplift_point)))
    high = _dollars(ltv * Decimal(str(item.churn_uplift_high)))
    confidence = Confidence.HIGH if high == low else Confidence.MEDIUM
    return ValueAtRisk(
        low=low,
        point=point,
        high=high,
        confidence=confidence,
        basis=(
            f"churn uplift {item.churn_uplift_low:.0%} to {item.churn_uplift_high:.0%} "
            f"on ${ltv:,.0f} lifetime value"
        ),
    )


def install_value_at_risk(item: InstallItem) -> ValueAtRisk:
    """Revenue-timing value: low downside to a short slip."""
    value = _dollars(item.revenue_timing_value)
    return ValueAtRisk(
        low=value,
        point=value,
        high=value,
        confidence=Confidence.HIGH,
        basis=f"revenue timing cost of a short slip, ${value:,.0f}",
    )


def pace_gap(commitment: BusinessCommitment, required_rate_per_week: float) -> float:
    """How far behind required pace the milestone runs, in [0, 1].

    Zero when on or ahead of pace, one when stalled. Pace is the only
    signal, so the figure is deterministic and easy to argue with.
    """
    if commitment.units_remaining == 0 or required_rate_per_week <= 0:
        return 0.0
    if commitment.current_rate_per_week <= 0:
        return 1.0
    gap = 1.0 - commitment.current_rate_per_week / required_rate_per_week
    return min(max(gap, 0.0), 1.0)


def buildout_value_at_risk(
    item: BuildoutItem, commitment: BusinessCommitment, required_rate_per_week: float
) -> ValueAtRisk:
    """The project draw at risk if the milestone slips.

    Behind pace, the whole draw is exposed: that is the point estimate.
    The low end scales the draw by the pace gap, the share already lost
    on the current trajectory, so the range is honest about uncertainty.
    """
    gap = pace_gap(commitment, required_rate_per_week)
    draw = commitment.draw_at_risk
    if gap == 0.0:
        return ValueAtRisk(
            low=_dollars(0),
            point=_dollars(0),
            high=_dollars(draw),
            confidence=Confidence.HIGH,
            basis=f"{commitment.name} on pace, ${draw:,.0f} draw not at risk",
        )
    return ValueAtRisk(
        low=_dollars(draw * Decimal(str(round(gap, 6)))),
        point=_dollars(draw),
        high=_dollars(draw),
        confidence=Confidence.MEDIUM,
        basis=(
            f"${draw:,.0f} draw at risk on {commitment.name}, "
            f"{commitment.units_remaining} units left at "
            f"{commitment.current_rate_per_week:.0f}/wk against "
            f"{required_rate_per_week:.0f}/wk required"
        ),
    )
