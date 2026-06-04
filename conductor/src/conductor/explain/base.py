"""The explainer contract and the one place explanations are attached.

An Explainer maps a DecisionRecord to prose. explain_plan attaches that
prose to copies of the records: the scorer's numbers, calls and ranks
pass through untouched, which a test asserts byte for byte.
"""

from __future__ import annotations

from typing import Protocol

from conductor.contracts.outputs import DecisionRecord, RankedPlan


class Explainer(Protocol):
    def explain(self, record: DecisionRecord) -> str:
        """Plain-language reasoning for one decision, house style."""
        ...


def explain_plan(plan: RankedPlan, explainer: Explainer) -> RankedPlan:
    """Return a copy of the plan with explanations filled in.

    The explanation field is the only thing that changes. Everything the
    scorer wrote is carried over as is.
    """
    explained = tuple(
        record.model_copy(update={"explanation": explainer.explain(record)})
        for record in plan.decisions
    )
    return plan.model_copy(update={"decisions": explained})
