"""Deadline pressure as a deterministic function of the board's clock.

The clock arrives as data. Nothing here reads wall time, so a board
scored tomorrow with the same `now` gives the same pressure it gave today.
"""

from __future__ import annotations

from datetime import datetime

from conductor.contracts.inputs import (
    BuildoutItem,
    Board,
    RepairItem,
    WorkItemBase,
)


def _clamp(value: float) -> float:
    return min(max(value, 0.0), 1.0)


def required_rate_per_week(units_remaining: int, deadline: datetime, now: datetime) -> float:
    """The weekly pace the milestone needs from this moment on."""
    weeks_left = (deadline - now).total_seconds() / (7 * 86400)
    if weeks_left <= 0:
        return float("inf") if units_remaining > 0 else 0.0
    return units_remaining / weeks_left


def time_urgency(item: WorkItemBase, now: datetime) -> float:
    """Share of the item's runway already spent, in [0, 1].

    An active outage with no recorded open time reads as fully urgent;
    work with no deadline reads as no time pressure at all.
    """
    if item.deadline is None:
        return 0.0
    start = item.opened_at or now
    total = (item.deadline - start).total_seconds()
    if total <= 0:
        return 1.0
    elapsed = (now - start).total_seconds()
    return _clamp(elapsed / total)


def deadline_pressure(item: WorkItemBase, board: Board) -> float:
    """Blend time urgency with pace risk, each weighing half.

    For simple SLA work the pace term is zero and pressure collapses to
    the time term. For milestone work behind pace, both terms load up.
    """
    urgency = time_urgency(item, board.now)
    pace_term = 0.0
    if isinstance(item, BuildoutItem):
        commitment = board.commitment(item.commitment_id)
        required = required_rate_per_week(
            commitment.units_remaining, commitment.deadline, board.now
        )
        if required == float("inf"):
            pace_term = 1.0
        elif required > 0:
            if commitment.current_rate_per_week <= 0:
                pace_term = 1.0
            else:
                pace_term = _clamp(1.0 - commitment.current_rate_per_week / required)
        urgency = max(urgency, time_urgency_for_commitment(commitment, board.now))
    elif isinstance(item, RepairItem):
        # An active outage for a work-from-home customer presses on a
        # livelihood. Treat a confirmed equipment fault as urgent now.
        if item.diagnostics_clean and item.customer.works_from_home:
            urgency = max(urgency, 1.0)
    return _clamp(0.5 * urgency + 0.5 * pace_term)


def time_urgency_for_commitment(commitment, now: datetime) -> float:
    total = (commitment.deadline - commitment.started_at).total_seconds()
    if total <= 0:
        return 1.0
    elapsed = (now - commitment.started_at).total_seconds()
    return _clamp(elapsed / total)
