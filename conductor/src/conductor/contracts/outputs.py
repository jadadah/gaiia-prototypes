"""Structured outputs: the decision record and the ranked plan.

Every decision the engine makes is written down completely: the inputs it
used, the factor breakdown, the value at risk with its uncertainty, the
call and the action class. The explanation layer reads from this record
and never writes to anything except the explanation field.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from conductor.contracts.inputs import WorkType


class CallType(StrEnum):
    DISPATCH = "dispatch"
    """Send a technician. A truck roll: always requires approval."""
    PRIORITIZE = "prioritize"
    """Move to the front of feasible work."""
    DEFER = "defer"
    """Let it slip, the cheapest call on the board."""
    REALLOCATE_TO = "reallocate_to"
    """Give this item's capacity to a higher-value commitment."""
    PROTECT = "protect"
    """Flagged high-risk: hold its place, never displaced."""


class ActionClass(StrEnum):
    REVERSIBLE_AUTO_ELIGIBLE = "reversible_auto_eligible"
    """Cheap to undo: re-sequence, defer, draft a message, request a diagnostic."""
    REQUIRES_APPROVAL = "requires_approval"
    """Rolls a truck or commits a technician's day. A human approves."""


class Confidence(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ValueAtRisk(BaseModel):
    """Dollars at stake, with a range when the model is uncertain."""

    model_config = ConfigDict(frozen=True)

    low: Decimal = Field(ge=0)
    point: Decimal = Field(ge=0)
    high: Decimal = Field(ge=0)
    confidence: Confidence
    basis: str
    """Plain statement of how the figure was derived, for the record."""


class FactorContribution(BaseModel):
    """One factor's share of the priority score, kept auditable."""

    model_config = ConfigDict(frozen=True)

    factor: str
    raw: float
    weight: float
    contribution: float


class TechnicianRecommendation(BaseModel):
    model_config = ConfigDict(frozen=True)

    technician_id: str
    technician_name: str
    reason: str
    fit_score: float


class DecisionRecord(BaseModel):
    """The complete, auditable record of one call.

    Mutable in exactly one place: the explanation field, filled in by the
    explanation layer after the ranking is final. Everything else is set
    by the scorer and treated as written in stone.
    """

    work_item_id: str
    work_type: WorkType
    title: str
    rank: int = Field(ge=1)
    priority_score: float
    value_at_risk: ValueAtRisk
    factors: tuple[FactorContribution, ...]
    inputs_used: tuple[str, ...]
    """The input facts this decision leaned on, named for the audit trail."""
    call: CallType
    action_class: ActionClass
    call_reason: str
    feasible_technician_ids: tuple[str, ...] = ()
    recommended_technician: TechnicianRecommendation | None = None
    displaced_in_favor_of: str | None = None
    """Set on REALLOCATE_TO records: the work item id that takes the capacity."""
    protected: bool = False
    explanation: str | None = None


class RankedPlan(BaseModel):
    """The morning's answer: every item ranked, every call recorded."""

    board_id: str
    now: datetime
    decisions: tuple[DecisionRecord, ...]
    protected_item_ids: tuple[str, ...]
    reallocated_item_ids: tuple[str, ...]
    summary: dict[str, int]
    """Counts per call type, for the one-glance read of the plan."""

    def decision_for(self, work_item_id: str) -> DecisionRecord:
        for d in self.decisions:
            if d.work_item_id == work_item_id:
                return d
        raise KeyError(work_item_id)
