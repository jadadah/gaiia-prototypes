"""Normalized inputs to the decision engine.

A Board is everything the engine needs to decide a morning: the competing
work, the available technicians, the business commitments behind buildout
work, the operator's tunable weights and the clock. The clock is input data
on purpose: the scorer never reads wall time, so the same board always
produces the same plan.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class FrozenModel(BaseModel):
    """Immutable base. Inputs are facts; nothing downstream mutates them."""

    model_config = ConfigDict(frozen=True)


class WorkType(StrEnum):
    REPAIR = "repair"
    INSTALL = "install"
    BUILDOUT = "buildout"


class AppointmentWindow(FrozenModel):
    """A promised customer window. A promise is a hard constraint."""

    start: datetime
    end: datetime


class Customer(FrozenModel):
    id: str
    name: str
    tenure_months: int = Field(ge=0)
    monthly_revenue: Decimal = Field(ge=0)
    lifetime_value: Decimal = Field(ge=0)
    works_from_home: bool = False


class WorkItemBase(FrozenModel):
    """Fields shared by every kind of work on the board."""

    id: str
    title: str
    territory: str
    required_skills: frozenset[str] = frozenset()
    parts_required: frozenset[str] = frozenset()
    appointment_window: AppointmentWindow | None = None
    deadline: datetime | None = None
    opened_at: datetime | None = None
    estimated_hours: float = Field(default=1.0, gt=0)
    protected: bool = False
    """Flagged high-risk: this item is never displaced by a reallocation."""
    original_technician_id: str | None = None
    """The technician with history on this customer, if any."""
    tags: frozenset[str] = frozenset()
    """Soft labels operator focus can match against, e.g. 'routine'."""


class RepairItem(WorkItemBase):
    """A service repair. Value at risk is churn-risk uplift times CLV."""

    work_type: Literal[WorkType.REPAIR] = WorkType.REPAIR
    customer: Customer
    churn_uplift_low: float = Field(ge=0, le=1)
    churn_uplift_point: float = Field(ge=0, le=1)
    churn_uplift_high: float = Field(ge=0, le=1)
    diagnostics_clean: bool = False
    """A passing remote diagnostic: the fault is premise equipment."""

    @model_validator(mode="after")
    def _ordered_uplift(self) -> RepairItem:
        if not self.churn_uplift_low <= self.churn_uplift_point <= self.churn_uplift_high:
            raise ValueError("churn uplift must satisfy low <= point <= high")
        return self


class InstallItem(WorkItemBase):
    """A new install. Low downside to a short slip: revenue-timing value."""

    work_type: Literal[WorkType.INSTALL] = WorkType.INSTALL
    customer: Customer | None = None
    revenue_timing_value: Decimal = Field(ge=0)
    """The cost of slipping this install by a day, in dollars."""


class BuildoutItem(WorkItemBase):
    """A unit of buildout work tied to a funded commitment."""

    work_type: Literal[WorkType.BUILDOUT] = WorkType.BUILDOUT
    commitment_id: str
    """The BusinessCommitment whose draw is at risk if the milestone slips."""


WorkItem = Annotated[
    RepairItem | InstallItem | BuildoutItem,
    Field(discriminator="work_type"),
]


class BusinessCommitment(FrozenModel):
    """A funded milestone, e.g. a grant draw tied to a delivery deadline."""

    id: str
    name: str
    draw_at_risk: Decimal = Field(ge=0)
    deadline: datetime
    started_at: datetime
    units_total: int = Field(gt=0)
    units_complete: int = Field(ge=0)
    current_rate_per_week: float = Field(ge=0)

    @property
    def units_remaining(self) -> int:
        return max(self.units_total - self.units_complete, 0)


class TechnicianCapacity(FrozenModel):
    id: str
    name: str
    skills: frozenset[str] = frozenset()
    territories: frozenset[str] = frozenset()
    parts_on_hand: frozenset[str] = frozenset()
    available_hours: float = Field(ge=0)
    distance_minutes: dict[str, float] = Field(default_factory=dict)
    """Travel proxy per work item id. Missing entries read as unknown."""


class OperatorWeights(FrozenModel):
    """Soft, tunable preferences. Hard constraints never live here.

    Defaults are calibrated so both gold scenarios pass unmodified: the
    weights shape ranking within a dollar band but a soft factor can never
    overturn a real dollar gap (max soft swing stays under one e-fold of
    value at risk).
    """

    pressure_weight: float = Field(default=2.0, ge=0)
    continuity_weight: float = Field(default=0.5, ge=0, le=1)
    focus_weight: float = Field(default=0.4, ge=0, le=1)
    proximity_weight: float = Field(default=0.3, ge=0, le=1)
    focus_tags: frozenset[str] = frozenset()
    """Work tags the operator is currently leaning into, e.g. 'buildout'."""


class Board(FrozenModel):
    """One morning's decision problem, complete and self-contained."""

    id: str
    now: datetime
    work_items: tuple[WorkItem, ...]
    technicians: tuple[TechnicianCapacity, ...]
    commitments: tuple[BusinessCommitment, ...] = ()
    weights: OperatorWeights = OperatorWeights()

    @model_validator(mode="after")
    def _resolvable_commitments(self) -> Board:
        known = {c.id for c in self.commitments}
        for item in self.work_items:
            if isinstance(item, BuildoutItem) and item.commitment_id not in known:
                raise ValueError(f"work item {item.id} references unknown commitment {item.commitment_id}")
        return self

    def commitment(self, commitment_id: str) -> BusinessCommitment:
        for c in self.commitments:
            if c.id == commitment_id:
                return c
        raise KeyError(commitment_id)
