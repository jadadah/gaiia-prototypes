"""conductor rank <board.json>: run a board, print the ranked plan.

A thin shell over the engine. Load the board, rank it, explain it,
print it. All decisions happen in the scorer; all prose happens in the
explain layer; nothing happens here but plumbing.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from conductor.contracts import ActionClass, Board
from conductor.explain import ExplainConfig, build_explainer, explain_plan
from conductor.scorer import rank


def _load_board(path: Path, now_override: str | None) -> Board:
    data = json.loads(path.read_text())
    if now_override:
        data["now"] = now_override
    return Board.model_validate(data)


def _print_plan(plan, as_json: bool) -> None:
    if as_json:
        print(plan.model_dump_json(indent=2))
        return

    print(f"\nBoard {plan.board_id}, decided as of {plan.now.isoformat()}")
    print(f"Calls: {plan.summary}\n")
    for d in plan.decisions:
        var = d.value_at_risk
        approval = (
            "needs approval"
            if d.action_class == ActionClass.REQUIRES_APPROVAL
            else "auto-eligible"
        )
        dollars = (
            f"${var.point:,.0f}"
            if var.low == var.high
            else f"${var.low:,.0f} to ${var.high:,.0f}"
        )
        print(f"#{d.rank}  [{d.call.value}] {d.title}")
        print(f"     value at risk {dollars} ({var.confidence.value} confidence), {approval}")
        if d.recommended_technician:
            print(f"     technician: {d.recommended_technician.technician_name}")
        if d.explanation:
            print(f"     {d.explanation}")
        print()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="conductor",
        description="Decide which work wins the day's technician-hours and explain the call.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    rank_cmd = sub.add_parser("rank", help="rank one or more boards and print the plans")
    rank_cmd.add_argument(
        "boards",
        type=Path,
        nargs="+",
        metavar="board",
        help="path to one or more board JSON files",
    )
    rank_cmd.add_argument(
        "--now",
        default=None,
        help="override the board clock (ISO timestamp) for reproducible runs",
    )
    rank_cmd.add_argument(
        "--no-llm",
        action="store_true",
        help="use the deterministic fallback explainer even when a key is set",
    )
    rank_cmd.add_argument("--json", action="store_true", help="print the plan as JSON")
    args = parser.parse_args(argv)

    if args.now:
        try:
            datetime.fromisoformat(args.now)
        except ValueError:
            parser.error(f"--now is not an ISO timestamp: {args.now}")

    explainer = build_explainer(ExplainConfig.from_env(use_llm=not args.no_llm))
    for board_path in args.boards:
        board = _load_board(board_path, args.now)
        plan = explain_plan(rank(board), explainer)
        _print_plan(plan, as_json=args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
