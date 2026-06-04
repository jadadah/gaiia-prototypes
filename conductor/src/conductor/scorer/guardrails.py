"""Guardrails: the autonomy boundary and the protection rule.

Two policies live here and nowhere else. First, the action class: any
call that commits technician time, rolling a truck or pulling a crew,
requires a human approval; any call that releases or re-sequences
capacity is cheap to undo and auto-eligible. Second, protection: a
flagged high-risk item is never displaced by a reallocation, full stop.
"""

from __future__ import annotations

from conductor.contracts.inputs import Board, BuildoutItem
from conductor.contracts.outputs import ActionClass, CallType
from conductor.scorer.pressure import required_rate_per_week
from conductor.scorer.value_at_risk import pace_gap

COMMITTING_CALLS = frozenset({CallType.DISPATCH, CallType.PRIORITIZE, CallType.PROTECT})
RELEASING_CALLS = frozenset({CallType.DEFER, CallType.REALLOCATE_TO})


def classify_action(call: CallType) -> ActionClass:
    """The engine recommends. Anything expensive to undo needs a human."""
    if call in COMMITTING_CALLS:
        return ActionClass.REQUIRES_APPROVAL
    return ActionClass.REVERSIBLE_AUTO_ELIGIBLE


def behind_pace_buildouts(board: Board) -> tuple[BuildoutItem, ...]:
    """Buildout items whose commitment misses at the current pace.

    Their presence turns deferrals into reallocations: freed capacity has
    somewhere valuable to go.
    """
    behind: list[BuildoutItem] = []
    for item in board.work_items:
        if not isinstance(item, BuildoutItem):
            continue
        commitment = board.commitment(item.commitment_id)
        required = required_rate_per_week(
            commitment.units_remaining, commitment.deadline, board.now
        )
        if commitment.units_remaining > 0 and pace_gap(commitment, required) > 0:
            behind.append(item)
    return tuple(sorted(behind, key=lambda i: i.id))
