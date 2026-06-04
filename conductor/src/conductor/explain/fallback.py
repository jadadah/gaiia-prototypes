"""The deterministic fallback explainer. No model, no key, no surprises.

Renders the decision record into house-style prose with templates. Every
number in the output is read straight from the record, so the text can
never disagree with the math.
"""

from __future__ import annotations

from decimal import Decimal

from conductor.contracts.outputs import (
    ActionClass,
    CallType,
    DecisionRecord,
)

_CALL_LINES = {
    CallType.DISPATCH: "Send a technician today.",
    CallType.PRIORITIZE: "This takes the capacity first.",
    CallType.DEFER: "This can wait.",
    CallType.REALLOCATE_TO: "Its hours move to higher-value work.",
    CallType.PROTECT: "Held in place, no reallocation touches it.",
}


def _money(value: Decimal) -> str:
    return f"${value:,.0f}"


class TemplateExplainer:
    """Deterministic templates over the record. The shipping default."""

    def explain(self, record: DecisionRecord) -> str:
        var = record.value_at_risk
        lines = [f"Rank {record.rank}. {_CALL_LINES[record.call]}"]

        if var.low == var.high:
            dollars = f"{_money(var.point)} at risk"
        else:
            dollars = (
                f"{_money(var.low)} to {_money(var.high)} at risk, "
                f"call it {_money(var.point)}"
            )
        lines.append(f"{dollars} ({var.confidence.value} confidence): {var.basis}.")

        lines.append(f"The call: {record.call_reason}.")

        if record.recommended_technician is not None:
            rec = record.recommended_technician
            lines.append(f"Recommended technician: {rec.technician_name}. {rec.reason}.")

        if record.displaced_in_favor_of is not None:
            lines.append(
                f"Capacity moves to {record.displaced_in_favor_of} and a reschedule "
                "message is drafted, easy to undo."
            )

        if record.action_class == ActionClass.REQUIRES_APPROVAL:
            lines.append("This commits a technician, so it needs your approval.")
        else:
            lines.append("Reversible, eligible to run on its own.")

        return " ".join(lines)
