"""Normalized contracts: the narrow boundary any stack can call.

Inputs describe the board (work, capacity, commitments, weights, the clock).
Outputs are the structured decision records the engine produces and the
explanation layer reads. Nothing outside these models crosses the boundary.
"""

from conductor.contracts.inputs import (
    AppointmentWindow,
    Board,
    BuildoutItem,
    BusinessCommitment,
    Customer,
    InstallItem,
    OperatorWeights,
    RepairItem,
    TechnicianCapacity,
    WorkItem,
)
from conductor.contracts.outputs import (
    ActionClass,
    CallType,
    Confidence,
    DecisionRecord,
    FactorContribution,
    RankedPlan,
    TechnicianRecommendation,
    ValueAtRisk,
)

__all__ = [
    "ActionClass",
    "AppointmentWindow",
    "Board",
    "BuildoutItem",
    "BusinessCommitment",
    "CallType",
    "Confidence",
    "Customer",
    "DecisionRecord",
    "FactorContribution",
    "InstallItem",
    "OperatorWeights",
    "RankedPlan",
    "RepairItem",
    "TechnicianCapacity",
    "TechnicianRecommendation",
    "ValueAtRisk",
    "WorkItem",
]
