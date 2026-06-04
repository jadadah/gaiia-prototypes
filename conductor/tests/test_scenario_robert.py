"""Gold test 1: Robert. The acceptance criteria from CLAUDE.md, as code.

A new, high-value, work-from-home customer with an equipment fault after
a clean diagnostic. The repair outranks a routine install, the original
installer beats the closer tech, and the value at risk lands between
$750 and $1,000. The truck roll requires a human approval.
"""

from decimal import Decimal

from conductor.contracts import ActionClass, CallType, Confidence
from conductor.scorer import rank


def test_repair_outranks_routine_install(robert_board):
    plan = rank(robert_board)
    repair = plan.decision_for("wo-robert-repair")
    install = plan.decision_for("wo-install-routine")
    assert repair.rank < install.rank
    assert repair.rank == 1


def test_value_at_risk_is_750_to_1000(robert_board):
    plan = rank(robert_board)
    var = plan.decision_for("wo-robert-repair").value_at_risk
    assert var.low == Decimal("750.00")
    assert var.high == Decimal("1000.00")
    assert Decimal("750") <= var.point <= Decimal("1000")
    assert var.confidence == Confidence.MEDIUM


def test_original_installer_beats_closer_tech(robert_board):
    plan = rank(robert_board)
    rec = plan.decision_for("wo-robert-repair").recommended_technician
    assert rec is not None
    assert rec.technician_id == "tech-shari"
    assert "continuity" in rec.reason or "original install" in rec.reason


def test_truck_roll_requires_approval_and_install_deferral_is_reversible(robert_board):
    plan = rank(robert_board)
    repair = plan.decision_for("wo-robert-repair")
    install = plan.decision_for("wo-install-routine")
    assert repair.call == CallType.DISPATCH
    assert repair.action_class == ActionClass.REQUIRES_APPROVAL
    assert install.call == CallType.DEFER
    assert install.action_class == ActionClass.REVERSIBLE_AUTO_ELIGIBLE


def test_decision_record_is_complete(robert_board):
    plan = rank(robert_board)
    repair = plan.decision_for("wo-robert-repair")
    assert repair.inputs_used
    assert any("diagnostic" in used for used in repair.inputs_used)
    factor_names = {f.factor for f in repair.factors}
    assert factor_names == {
        "value_at_risk",
        "deadline_pressure",
        "relationship_continuity",
        "operator_focus",
    }
