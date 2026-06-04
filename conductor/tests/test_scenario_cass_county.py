"""Gold test 2: Cass County. The acceptance criteria from CLAUDE.md, as code.

A grant milestone behind pace with about $310,000 of draw exposure. The
engine reallocates low-risk routine capacity to the buildout, protects
the flagged high-risk tickets and never touches the protected items.
Same engine as Robert's board, opposite-feeling call.
"""

from decimal import Decimal

from conductor.contracts import ActionClass, CallType
from conductor.scorer import rank

ROUTINE_IDS = {"wo-install-elm", "wo-install-pine", "wo-repair-settled"}


def test_buildout_ranks_first_with_draw_at_risk(cass_board):
    plan = rank(cass_board)
    buildout = plan.decision_for("wo-cass-push")
    assert buildout.rank == 1
    assert buildout.value_at_risk.point == Decimal("310000.00")
    assert buildout.call == CallType.PRIORITIZE
    assert buildout.action_class == ActionClass.REQUIRES_APPROVAL


def test_low_risk_routine_capacity_reallocates_to_the_buildout(cass_board):
    plan = rank(cass_board)
    assert set(plan.reallocated_item_ids) == ROUTINE_IDS
    for item_id in ROUTINE_IDS:
        decision = plan.decision_for(item_id)
        assert decision.call == CallType.REALLOCATE_TO
        assert decision.displaced_in_favor_of == "wo-cass-push"
        assert decision.action_class == ActionClass.REVERSIBLE_AUTO_ELIGIBLE
        assert "reschedule" in decision.call_reason


def test_protected_ticket_is_never_touched(cass_board):
    plan = rank(cass_board)
    protected = plan.decision_for("wo-acct-meyer-repair")
    assert protected.call == CallType.PROTECT
    assert protected.work_item_id in plan.protected_item_ids
    assert protected.work_item_id not in plan.reallocated_item_ids
    assert protected.displaced_in_favor_of is None
    # The protected ticket keeps its technician while capacity moves.
    assert protected.recommended_technician is not None
    assert protected.recommended_technician.technician_id == "tech-lena"


def test_protected_ticket_still_outranks_routine_work(cass_board):
    plan = rank(cass_board)
    protected = plan.decision_for("wo-acct-meyer-repair")
    for item_id in ROUTINE_IDS:
        assert protected.rank < plan.decision_for(item_id).rank
