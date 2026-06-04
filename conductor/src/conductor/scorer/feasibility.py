"""The hard-constraint filter. Non-negotiable, kept apart from the score.

Skill, territory, availability and the appointment window decide whether
a technician can take an item at all. Nothing here is weighted and
nothing here is tunable. An infeasible pairing is simply off the table.
"""

from __future__ import annotations

from conductor.contracts.inputs import Board, BuildoutItem, TechnicianCapacity, WorkItemBase


def is_feasible(item: WorkItemBase, tech: TechnicianCapacity, board: Board) -> tuple[bool, str]:
    """Whether this technician can take this item, with the failing reason.

    A repair or install is one visit, so one technician needs the whole
    job's hours. Buildout is crew work that pools hours, so any available
    time on a qualified technician counts.
    """
    if not item.required_skills <= tech.skills:
        missing = ", ".join(sorted(item.required_skills - tech.skills))
        return False, f"missing skill: {missing}"
    if tech.territories and item.territory not in tech.territories:
        return False, f"out of territory: {item.territory}"
    if not item.parts_required <= tech.parts_on_hand:
        short = ", ".join(sorted(item.parts_required - tech.parts_on_hand))
        return False, f"missing parts: {short}"
    if isinstance(item, BuildoutItem):
        if tech.available_hours <= 0:
            return False, "not enough hours available"
    elif tech.available_hours < item.estimated_hours:
        return False, "not enough hours available"
    if item.appointment_window is not None and item.appointment_window.end < board.now:
        return False, "appointment window already passed"
    return True, "feasible"


def feasible_technicians(item: WorkItemBase, board: Board) -> tuple[TechnicianCapacity, ...]:
    """Every technician who can take the item, in stable id order."""
    matches = [
        tech
        for tech in sorted(board.technicians, key=lambda t: t.id)
        if is_feasible(item, tech, board)[0]
    ]
    return tuple(matches)
