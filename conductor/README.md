# Conductor

A decision engine for field operations. Given the day's work, the available crew and what the business is trying to protect, Conductor decides which work wins an operator's scarce technician-hours and explains the call in dollars. It is not a scheduler and not a dispatch tool. The decision is the product.

Two rules hold everywhere:

1. **The deterministic model decides. The LLM explains.** A pure scorer computes value-at-risk and the ranking. Same inputs, same ranking, every time. The LLM turns a finished decision record into plain language and never produces or changes a number.
2. **The engine recommends. It does not execute irreversible actions.** Anything that rolls a truck or commits a technician's day requires a human approval.

See `CLAUDE.md` for the full spec and `/docs` for the product memo and decision log.

## Quickstart

Prerequisites: [Python 3.12](https://www.python.org/downloads/) and [uv](https://docs.astral.sh/uv/). If Python 3.12 is missing, uv fetches it for you.

One command runs both gold scenarios and prints the ranked calls with explanations (`uv run` installs the environment on first use):

```sh
uv run conductor rank fixtures/robert_board.json fixtures/cass_county_board.json
```

No key needed: without `ANTHROPIC_API_KEY` the deterministic fallback writes the explanations and the engine runs dry. With a key set, a configurable Claude model (`claude-sonnet-4-6` by default, override with `CONDUCTOR_EXPLAIN_MODEL`) writes them instead. Either way the numbers come from the record, never from the model.

To run the test suite: `uv run pytest`.

Useful flags: `--no-llm` forces the fallback, `--json` prints the full structured plan, `--now <ISO timestamp>` overrides the board clock for reproducible runs.

## The two gold scenarios

Both are seeded fixtures and pytest cases. They are the acceptance tests: the engine must reproduce both calls exactly. Same engine, opposite-feeling calls.

- **Robert (repair).** A new, high-value, work-from-home customer with an equipment fault after a clean diagnostic. The repair outranks a routine install at $750 to $1,000 of churn risk, and the original installer is recommended over the closer tech. The truck roll needs approval.
- **Cass County (buildout).** A grant milestone behind pace with about $310,000 of draw exposure. Low-risk routine capacity reallocates to the buildout, reschedule messages are drafted, and the flagged high-risk tickets are protected and never touched.

If a change breaks either test, that is a regression.

## Layout

| Package | Job |
|---|---|
| `conductor.contracts` | Pydantic schemas, the narrow contract any stack can call |
| `conductor.scorer` | The deterministic core. Pure functions, no clock, no randomness, no model |
| `conductor.explain` | Plain-language explanations with a deterministic no-key fallback |
| `conductor.cli` | `conductor rank <board.json>`, a thin shell over the engine |

Phase 2 adds the REST API, the MCP adapter and override capture.
