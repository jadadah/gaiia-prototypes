# Conductor: Claude Code kickoff prompt

Paste this as your first message in Claude Code, with CLAUDE.md at the repo root and the memo plus decision log in /docs.

---

Read CLAUDE.md first. We are building the Conductor decision engine it describes. The product memo and decision log in /docs are background if you want the full picture, but CLAUDE.md is the source of truth.

Start in plan mode. Propose a Phase 1 plan and the repo structure, then stop and show me before you build anything.

Phase 1 goal: a runnable deterministic core that reproduces the two gold scenarios with explanations. Build:

1. The Pydantic contracts for the normalized inputs and for the DecisionRecord and RankedPlan outputs.
2. The deterministic scorer: value-at-risk per work type, a hard-constraint feasibility filter, soft-preference weighting, a reproducible priority ranking and a structured decision record per item. Pure functions, no model calls.
3. The two scenarios, Robert and Cass County, as seeded fixtures and as pytest cases that assert the calls in the acceptance section of CLAUDE.md. The tests are the spec.
4. The explanation layer: it takes a DecisionRecord and returns plain-language reasoning through a configurable Claude model, with a deterministic fallback so it runs with no key. It must never alter a number or the ranking.
5. A thin entry point, a CLI or a single /rank call, that takes a board and prints the ranked plan with explanations.

Hold the two hard rules from CLAUDE.md. The deterministic model decides and the LLM only explains. The engine recommends but never executes an irreversible action.

Confirm the current Anthropic Python SDK version, a current Sonnet-class model id and the MCP Python SDK pattern against the official docs before you wire them, since your training may be stale.

Stop after Phase 1 so I can run the two scenarios and review. We will do the REST API and the MCP adapter in Phase 2.
