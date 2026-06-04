from datetime import datetime
from decimal import Decimal

from conductor.contracts.inputs import (
    AppointmentWindow,
    Board,
    InstallItem,
    TechnicianCapacity,
)
from conductor.scorer.feasibility import feasible_technicians, is_feasible


def make_item(**overrides) -> InstallItem:
    fields = dict(
        id="i1",
        title="install",
        territory="east",
        required_skills=frozenset({"install"}),
        estimated_hours=2.0,
        revenue_timing_value=Decimal("60"),
    )
    fields.update(overrides)
    return InstallItem(**fields)


def make_tech(**overrides) -> TechnicianCapacity:
    fields = dict(
        id="t1",
        name="Tech",
        skills=frozenset({"install"}),
        territories=frozenset({"east"}),
        available_hours=8.0,
    )
    fields.update(overrides)
    return TechnicianCapacity(**fields)


def make_board(item, *techs) -> Board:
    return Board(
        id="b",
        now=datetime(2026, 6, 2, 7),
        work_items=(item,),
        technicians=tuple(techs),
    )


def test_missing_skill_is_infeasible():
    item = make_item(required_skills=frozenset({"drop"}))
    tech = make_tech()
    ok, reason = is_feasible(item, tech, make_board(item, tech))
    assert not ok and "skill" in reason


def test_out_of_territory_is_infeasible():
    item = make_item(territory="west")
    tech = make_tech()
    ok, reason = is_feasible(item, tech, make_board(item, tech))
    assert not ok and "territory" in reason


def test_missing_parts_are_infeasible():
    item = make_item(parts_required=frozenset({"ont"}))
    tech = make_tech()
    ok, reason = is_feasible(item, tech, make_board(item, tech))
    assert not ok and "parts" in reason


def test_not_enough_hours_is_infeasible():
    item = make_item(estimated_hours=4.0)
    tech = make_tech(available_hours=3.0)
    ok, reason = is_feasible(item, tech, make_board(item, tech))
    assert not ok and "hours" in reason


def test_past_appointment_window_is_infeasible():
    item = make_item(
        appointment_window=AppointmentWindow(
            start=datetime(2026, 6, 1, 9), end=datetime(2026, 6, 1, 12)
        )
    )
    tech = make_tech()
    ok, reason = is_feasible(item, tech, make_board(item, tech))
    assert not ok and "window" in reason


def test_feasible_technicians_come_back_in_stable_id_order():
    item = make_item()
    b = make_tech(id="t-b")
    a = make_tech(id="t-a")
    board = make_board(item, b, a)
    assert [t.id for t in feasible_technicians(item, board)] == ["t-a", "t-b"]


def test_hard_constraints_filter_rather_than_weight():
    """An infeasible pairing is off the table, not scored low."""
    item = make_item(required_skills=frozenset({"drop"}))
    tech = make_tech()
    board = make_board(item, tech)
    assert feasible_technicians(item, board) == ()
