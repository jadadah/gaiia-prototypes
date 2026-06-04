from datetime import datetime
from decimal import Decimal

from conductor.contracts.inputs import (
    BuildoutItem,
    BusinessCommitment,
    Customer,
    InstallItem,
    RepairItem,
)
from conductor.contracts.outputs import Confidence
from conductor.scorer.value_at_risk import (
    buildout_value_at_risk,
    install_value_at_risk,
    pace_gap,
    repair_value_at_risk,
)


def make_repair(**overrides) -> RepairItem:
    fields = dict(
        id="r1",
        title="repair",
        territory="t",
        customer=Customer(
            id="c1",
            name="Cust",
            tenure_months=5,
            monthly_revenue=Decimal("90"),
            lifetime_value=Decimal("5000"),
        ),
        churn_uplift_low=0.15,
        churn_uplift_point=0.18,
        churn_uplift_high=0.2,
    )
    fields.update(overrides)
    return RepairItem(**fields)


def make_commitment(**overrides) -> BusinessCommitment:
    fields = dict(
        id="cm1",
        name="Milestone",
        draw_at_risk=Decimal("310000"),
        deadline=datetime(2026, 6, 30, 17),
        started_at=datetime(2025, 12, 1, 8),
        units_total=400,
        units_complete=352,
        current_rate_per_week=8.0,
    )
    fields.update(overrides)
    return BusinessCommitment(**fields)


def test_repair_var_is_churn_uplift_times_ltv():
    var = repair_value_at_risk(make_repair())
    assert var.low == Decimal("750.00")
    assert var.point == Decimal("900.00")
    assert var.high == Decimal("1000.00")
    assert var.confidence == Confidence.MEDIUM


def test_repair_var_with_no_spread_is_high_confidence():
    var = repair_value_at_risk(
        make_repair(churn_uplift_low=0.1, churn_uplift_point=0.1, churn_uplift_high=0.1)
    )
    assert var.low == var.point == var.high == Decimal("500.00")
    assert var.confidence == Confidence.HIGH


def test_install_var_is_revenue_timing_value():
    item = InstallItem(id="i1", title="install", territory="t", revenue_timing_value=Decimal("60"))
    var = install_value_at_risk(item)
    assert var.point == Decimal("60.00")
    assert var.confidence == Confidence.HIGH


def test_buildout_var_behind_pace_exposes_the_draw():
    commitment = make_commitment()
    item = BuildoutItem(id="b1", title="push", territory="t", commitment_id="cm1")
    var = buildout_value_at_risk(item, commitment, required_rate_per_week=12.0)
    assert var.point == Decimal("310000.00")
    assert var.high == Decimal("310000.00")
    assert Decimal("0") < var.low < var.point
    assert var.confidence == Confidence.MEDIUM


def test_buildout_var_on_pace_is_zero_point():
    commitment = make_commitment(current_rate_per_week=20.0)
    item = BuildoutItem(id="b1", title="push", territory="t", commitment_id="cm1")
    var = buildout_value_at_risk(item, commitment, required_rate_per_week=12.0)
    assert var.point == Decimal("0.00")
    assert var.confidence == Confidence.HIGH


def test_pace_gap_bounds():
    assert pace_gap(make_commitment(current_rate_per_week=0.0), 12.0) == 1.0
    assert pace_gap(make_commitment(current_rate_per_week=12.0), 12.0) == 0.0
    assert pace_gap(make_commitment(units_complete=400), 12.0) == 0.0
    assert 0.3 < pace_gap(make_commitment(), 12.0) < 0.35
