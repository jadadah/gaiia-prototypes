import json
from pathlib import Path

import pytest

from conductor.contracts import Board

FIXTURES = Path(__file__).parent.parent / "fixtures"


def load_board(name: str) -> Board:
    return Board.model_validate(json.loads((FIXTURES / name).read_text()))


@pytest.fixture
def robert_board() -> Board:
    return load_board("robert_board.json")


@pytest.fixture
def cass_board() -> Board:
    return load_board("cass_county_board.json")
