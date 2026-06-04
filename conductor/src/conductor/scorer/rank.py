"""rank(board) -> RankedPlan, the single entry point of the core.

The flow: feasibility filters, value at risk and pressure score, the
ranking sorts on dollars first, then a capacity pass turns the ranking
into calls. Protected items get their capacity reserved before anything
else, so a reallocation can never touch them. Everything is pure: the
only clock is board.now and the only order is the deterministic one.
"""

from __future__ import annotations

from collections import Counter

from conductor.contracts.inputs import (
    Board,
    BuildoutItem,
    InstallItem,
    RepairItem,
    TechnicianCapacity,
    WorkItem,
)
from conductor.contracts.outputs import (
    CallType,
    DecisionRecord,
    RankedPlan,
    TechnicianRecommendation,
    ValueAtRisk,
)
from conductor.scorer.feasibility import feasible_technicians
from conductor.scorer.guardrails import behind_pace_buildouts, classify_action
from conductor.scorer.pressure import deadline_pressure, required_rate_per_week
from conductor.scorer.score import continuity_signal, focus_signal, priority_score
from conductor.scorer.tech_fit import recommend_technician
from conductor.scorer.value_at_risk import (
    buildout_value_at_risk,
    install_value_at_risk,
    repair_value_at_risk,
)


def _value_at_risk(item: WorkItem, board: Board) -> ValueAtRisk:
    if isinstance(item, RepairItem):
        return repair_value_at_risk(item)
    if isinstance(item, InstallItem):
        return install_value_at_risk(item)
    commitment = board.commitment(item.commitment_id)
    required = required_rate_per_week(commitment.units_remaining, commitment.deadline, board.now)
    return buildout_value_at_risk(item, commitment, required)


def _inputs_used(item: WorkItem, board: Board) -> tuple[str, ...]:
    """Name the facts the decision leaned on, for the audit trail."""
    used: list[str] = []
    if isinstance(item, RepairItem):
        c = item.customer
        used.append(f"customer lifetime value ${c.lifetime_value:,.0f}")
        used.append(f"tenure {c.tenure_months} months")
        used.append(
            f"churn uplift {item.churn_uplift_low:.0%} to {item.churn_uplift_high:.0%}"
        )
        if c.works_from_home:
            used.append("customer works from home")
        if item.diagnostics_clean:
            used.append("remote diagnostic passed clean, fault reads as premise equipment")
    elif isinstance(item, InstallItem):
        used.append(f"revenue timing value ${item.revenue_timing_value:,.0f}")
    else:
        commitment = board.commitment(item.commitment_id)
        required = required_rate_per_week(
            commitment.units_remaining, commitment.deadline, board.now
        )
        used.append(f"draw at risk ${commitment.draw_at_risk:,.0f}")
        used.append(
            f"{commitment.units_complete} of {commitment.units_total} units complete"
        )
        used.append(
            f"pace {commitment.current_rate_per_week:.0f}/wk against "
            f"{required:.1f}/wk required"
        )
        used.append(f"deadline {commitment.deadline.date().isoformat()}")
    if item.deadline is not None:
        used.append(f"work deadline {item.deadline.date().isoformat()}")
    if item.protected:
        used.append("flagged high risk, protected")
    return tuple(used)


class _Allocator:
    """Greedy technician-hour ledger, walked in a deterministic order.

    This is allocation, not scheduling: it answers which work wins hours,
    never when or in what route order the day runs.
    """

    def __init__(self, technicians: tuple[TechnicianCapacity, ...]) -> None:
        self.remaining = {t.id: t.available_hours for t in sorted(technicians, key=lambda t: t.id)}

    def take_single(self, hours: float, preferred: str | None, feasible_ids: tuple[str, ...]) -> bool:
        """One visit needs one technician with enough of the day left."""
        order = [t for t in ([preferred] if preferred else []) if t in feasible_ids]
        order += [t for t in sorted(feasible_ids) if t not in order]
        for tech_id in order:
            if self.remaining.get(tech_id, 0.0) >= hours:
                self.remaining[tech_id] -= hours
                return True
        return False

    def take_crew(self, hours: float, feasible_ids: tuple[str, ...]) -> float:
        """Crew work can pool hours across technicians. Returns hours taken."""
        taken = 0.0
        for tech_id in sorted(feasible_ids):
            if taken >= hours:
                break
            grab = min(self.remaining.get(tech_id, 0.0), hours - taken)
            if grab > 0:
                self.remaining[tech_id] -= grab
                taken += grab
        return taken


def rank(board: Board) -> RankedPlan:
    """Decide the board. Same board in, same plan out, every time."""
    scored: list[dict] = []
    for item in board.work_items:
        feasible = feasible_technicians(item, board)
        feasible_ids = tuple(t.id for t in feasible)
        var = _value_at_risk(item, board)
        pressure = deadline_pressure(item, board)
        continuity = continuity_signal(item, feasible_ids)
        focus = focus_signal(item, board)
        score, factors = priority_score(var, pressure, continuity, focus, board)
        scored.append(
            {
                "item": item,
                "feasible": feasible,
                "feasible_ids": feasible_ids,
                "var": var,
                "pressure": pressure,
                "score": score,
                "factors": factors,
            }
        )

    # The ranking: dollars lead, then pressure, then a stable id order so
    # the sort is a total order and the plan is reproducible.
    scored.sort(
        key=lambda s: (
            -s["score"],
            -float(s["var"].point),
            -s["pressure"],
            s["item"].id,
        )
    )

    # The capacity pass. Protected items reserve their hours first: a
    # reallocation draws only from what is left, so it can never touch them.
    allocator = _Allocator(board.technicians)
    draws = behind_pace_buildouts(board)
    draw_ids = {d.id for d in draws}
    protected_first = [s for s in scored if s["item"].protected and s["item"].id not in draw_ids]
    reserved = {s["item"].id for s in protected_first}
    allocation_order = protected_first + [s for s in scored if s["item"].id not in reserved]

    allocated: dict[str, bool] = {}
    recommendations: dict[str, TechnicianRecommendation | None] = {}
    for s in allocation_order:
        item = s["item"]
        rec = recommend_technician(item, s["feasible"], board)
        recommendations[item.id] = rec
        if not s["feasible_ids"]:
            allocated[item.id] = False
            continue
        if isinstance(item, BuildoutItem):
            taken = allocator.take_crew(item.estimated_hours, s["feasible_ids"])
            allocated[item.id] = taken > 0
        else:
            preferred = rec.technician_id if rec else None
            allocated[item.id] = allocator.take_single(
                item.estimated_hours, preferred, s["feasible_ids"]
            )

    # Reallocation context: freed capacity goes to the highest-ranked
    # behind-pace buildout, if there is one.
    draw_target: str | None = None
    for s in scored:
        if s["item"].id in draw_ids and allocated.get(s["item"].id):
            draw_target = s["item"].id
            break

    decisions: list[DecisionRecord] = []
    protected_ids: list[str] = []
    reallocated_ids: list[str] = []
    for position, s in enumerate(scored, start=1):
        item = s["item"]
        got_capacity = allocated.get(item.id, False)
        displaced_for: str | None = None

        if not s["feasible_ids"]:
            call = CallType.DEFER
            reason = "no feasible technician today, holds until one frees up"
        elif got_capacity and item.id == draw_target:
            call = CallType.PRIORITIZE
            reason = (
                "the draw on this milestone dwarfs the cost of routine work "
                "slipping, so it takes the freed capacity"
            )
        elif got_capacity and item.protected and draw_target is not None:
            call = CallType.PROTECT
            reason = "flagged high risk, holds its technician while capacity moves"
            protected_ids.append(item.id)
        elif got_capacity and isinstance(item, RepairItem):
            call = CallType.DISPATCH
            reason = "the dollars at risk justify the truck roll today"
        elif got_capacity:
            call = CallType.DISPATCH
            reason = "fits today's capacity at its current priority"
        elif draw_target is not None and not item.protected:
            call = CallType.REALLOCATE_TO
            displaced_for = draw_target
            reason = (
                "low risk routine work, its hours move to the milestone and a "
                "reschedule message is drafted for the customer"
            )
            reallocated_ids.append(item.id)
        elif item.protected:
            # Protection held but capacity ran out anyway: never reallocate,
            # surface it as protected and waiting.
            call = CallType.PROTECT
            reason = "flagged high risk, protected from reallocation, waiting on capacity"
            protected_ids.append(item.id)
        else:
            call = CallType.DEFER
            reason = "can slip a day at low cost"

        decisions.append(
            DecisionRecord(
                work_item_id=item.id,
                work_type=item.work_type,
                title=item.title,
                rank=position,
                priority_score=s["score"],
                value_at_risk=s["var"],
                factors=s["factors"],
                inputs_used=_inputs_used(item, board),
                call=call,
                action_class=classify_action(call),
                call_reason=reason,
                feasible_technician_ids=s["feasible_ids"],
                recommended_technician=recommendations[item.id],
                displaced_in_favor_of=displaced_for,
                protected=item.protected,
            )
        )

    summary = Counter(d.call.value for d in decisions)
    return RankedPlan(
        board_id=board.id,
        now=board.now,
        decisions=tuple(decisions),
        protected_item_ids=tuple(protected_ids),
        reallocated_item_ids=tuple(reallocated_ids),
        summary=dict(sorted(summary.items())),
    )
