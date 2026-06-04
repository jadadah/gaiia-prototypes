# CLAUDE.md: gaiia Conductor (decision engine)

## What we're building
Conductor is a decision engine for field operations. Given the day's work, the available crew and what the business is trying to protect, it decides which work wins an operator's scarce technician-hours and explains the call in dollars. It is not a scheduler and not a dispatch tool. The work can live anywhere. The decision is the product.

This repo is the engine: a decision service with a deterministic core, an explanation layer, an API and an MCP adapter. The product memo and the decision log are in /docs for full background. This file is the source of truth.

## Two rules that must not be violated

**1. The deterministic model decides. The LLM explains.**
- A pure scorer computes value-at-risk and the ranking. Same inputs produce the same ranking, every time. No randomness, no model calls inside the scorer.
- The LLM turns a finished decision record into plain language. It never produces or changes a number, a score or a ranking.
- If those two ever blur in the code, stop and flag it.

**2. The engine recommends. It does not execute irreversible actions.**
- Each recommended action is classified reversible-auto-eligible (request a remote diagnostic, re-sequence a low-risk queue, draft a message) or requires-approval (roll a truck, commit a technician's day).
- The engine never rolls a truck or commits a tech's day on its own. Execution of irreversible actions is out of scope. A human approves them.

## The decision logic
Per work item, the scorer produces a priority score from:
- value-at-risk in dollars (the lead factor: what it costs to lose or mishandle this work)
- deadline pressure
- feasibility (hard constraints: skill, availability, parts, appointment window, territory)
- relationship continuity (soft)
- operator focus, a tunable strategy weight (soft)

Keep hard constraints (filter feasibility, non-negotiable) separate from soft preferences (shape the score, tunable per operator).

value-at-risk by work type:
- repair: churn-risk uplift times customer lifetime value
- buildout milestone: the project draw or funding at risk if the milestone slips
- install: revenue-timing value (low downside to a short slip)

Every decision produces a structured record: the inputs used, the factor breakdown, the value-at-risk figure (with a confidence and a range when uncertain), the call and the action class. The explanation layer reads from this record.

## Overrides and learning
When a human overrides a call, capture the override and its reason as a learning signal, and propose a weight or guardrail change for review. Never silently mutate the model. The human stays the arbiter.

## Architecture
- `contracts`: Pydantic schemas. Normalized inputs (WorkItem, TechnicianCapacity, Constraint, BusinessCommitment, OperatorWeights) and outputs (DecisionRecord, RankedPlan). This is the narrow contract any stack can call.
- `scorer`: the deterministic core. Pure functions. This is the IP.
- `explain`: the LLM explanation layer. Reads a DecisionRecord, returns prose. Model-agnostic and configurable. Includes a deterministic fallback so the engine runs with no model and no key.
- `api`: a FastAPI service. POST /rank, GET /decisions/{id}, POST /overrides.
- `mcp`: an MCP adapter exposing rank_work, explain_decision and record_override as tools, so an operator's own AI tools or gaiia can call the engine. You bring the model, we bring the logic.

## Stack
Python 3.12+, Pydantic v2, FastAPI, pytest. The Anthropic Python SDK for the explanation layer. The MCP Python SDK for the adapter. Use uv for env and deps.
Confirm current SDK versions, the model id and MCP patterns against docs.claude.com/en/api and the Claude Code docs before wiring them. Training data may be stale.
Explanation model: a current cost-effective Sonnet-class Claude model, set in config, swappable.

## Scope, build in this order
- Phase 1 (now): contracts, scorer, the two scenario tests, the explain layer with fallback, and a thin CLI or /rank entry point to run a board. Goal: feed the two seeded boards, get the right ranked calls with explanations, reproducibly.
- Phase 2: the full REST API, the MCP adapter, override capture and a learning-signal store.
- Phase 3 (later): operator-tunable weight config, a scenario-testing harness, persistence.
- Do not build: a scheduler, route optimization, a churn model, a UI, auth. The engine consumes signals and returns decisions.

## Acceptance: the two scenarios are the gold tests
Seed both as fixtures and assert the engine reproduces them.
1. **Robert (repair).** New, high-value, works from home, equipment fault after a clean diagnostic. The engine ranks his repair above a routine install, recommends the original installer over a closer tech, value-at-risk roughly $750 to $1,000.
2. **Cass County (buildout).** A grant milestone behind pace, illustrative draw exposure around $310,000 if it slips. The engine reallocates low-risk routine capacity to the buildout, protects the flagged high-risk tickets (the Roberts) and never touches the protected items.

Same engine, opposite-feeling calls, both reproducible. If a change breaks either, that is a regression.

## Conventions
- Keep the scorer pure and unit-tested. The tests are the spec.
- User-facing output text follows the house style: no em-dashes, no Oxford comma.
- Small, reviewable commits. Update this file when an architectural decision changes.
