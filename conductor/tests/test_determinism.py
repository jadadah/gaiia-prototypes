"""Rule one, enforced: same inputs, same ranking, every time.

The scorer is pure. No wall clock, no randomness, no model calls. These
tests pin that down both behaviorally (identical plans across runs and
across input orderings) and structurally (the scorer package never
imports a clock, a random source or a model SDK).
"""

import ast
from pathlib import Path

import pytest

from conductor.scorer import rank
from conftest import load_board

SCORER_DIR = Path(__file__).parent.parent / "src" / "conductor" / "scorer"

FORBIDDEN_CALLS = {"datetime.now", "datetime.utcnow", "date.today", "time.time", "perf_counter"}
FORBIDDEN_MODULES = {"random", "time", "anthropic", "secrets", "uuid"}


@pytest.mark.parametrize("fixture", ["robert_board.json", "cass_county_board.json"])
def test_same_board_gives_byte_identical_plans(fixture):
    board = load_board(fixture)
    first = rank(board).model_dump_json()
    second = rank(board).model_dump_json()
    assert first == second


@pytest.mark.parametrize("fixture", ["robert_board.json", "cass_county_board.json"])
def test_input_order_does_not_change_the_decisions(fixture):
    board = load_board(fixture)
    shuffled = board.model_copy(
        update={
            "work_items": tuple(reversed(board.work_items)),
            "technicians": tuple(reversed(board.technicians)),
        }
    )
    original = rank(board)
    reordered = rank(shuffled)
    assert [d.work_item_id for d in original.decisions] == [
        d.work_item_id for d in reordered.decisions
    ]
    assert [d.call for d in original.decisions] == [d.call for d in reordered.decisions]
    assert [d.priority_score for d in original.decisions] == [
        d.priority_score for d in reordered.decisions
    ]


def test_scorer_package_never_touches_clock_random_or_model():
    for path in SCORER_DIR.rglob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names]
                module = getattr(node, "module", None)
                roots = {n.split(".")[0] for n in names if n}
                if module:
                    roots.add(module.split(".")[0])
                forbidden = roots & FORBIDDEN_MODULES
                assert not forbidden, f"{path.name} imports {forbidden}"
        source = path.read_text()
        for call in FORBIDDEN_CALLS:
            assert call not in source, f"{path.name} reads the clock via {call}"
