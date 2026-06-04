# gaiia Conductor: Decision Log

Purpose: the one-page spine of the product and the argument. Use it as the panel-defense cheat sheet for the live segment, and as the handoff if a fresh chat or teammate picks this up. Current as of the v4 memo. Style rules apply: no em-dashes, no Oxford comma.

## The one-liner
Conductor is a decision engine for field operations. It decides which work wins an operator's scarce technician-hours, explains the economic trade-off in dollars and learns from the human who makes the call.

## Locked decisions
- **Product.** A decision engine, not a scheduler. The work can live anywhere, the decision is the product. Repeatable, tunable, traceable.
- **Category.** Field-operations decision intelligence.
- **Beachhead.** A regional fiber operator, about 40 technicians, on a fragmented post-acquisition stack. It feels constrained crews, rising margin expectations and decisions that must hold up to scrutiny, all at once.
- **User, buyer, sponsor.** Dispatcher or field-ops lead (daily user). VP Operations, COO or GM (buyer). CFO, CEO or operating partner (economic sponsor).
- **Problem.** Invisible contention. Repairs, installs and buildout commitments fight for the same crew while living in systems that can't see each other, with no common yardstick. The most important call of the day gets made blind and unauditable.
- **Wedge.** Cross-queue technician-hour allocation. Avoided truck rolls are the legible entry ROI, not the product. Land the decision, grow the decisions.
- **Decision logic.** A deterministic scoring model makes the call (value-at-risk in dollars, weighed against deadline pressure, feasibility, relationship history, operator focus). The LLM explains, it does not invent the number. The human approves. Every override is a learning signal proposed for review, never a silent model change.
- **Autonomy boundary.** Automate the cheap, reversible work (invoke a remote diagnostic, re-sequence a low-risk queue, draft a message). Never auto-roll a truck or commit a technician's day. The expensive, hard-to-undo calls need a human.
- **Boundary vs gaiia.** Workforce executes. Workflows orchestrates. Conductor decides. The dashboard shows the day, Conductor decides it. The hard part is not wiring conditions, it is maintaining a trusted decision model.
- **Architecture.** API-first decision service. Native on gaiia for the richest context, a narrow contract for any stack, an MCP adapter so an operator's own AI tools can call it. You bring the model of choice, we bring the logic. The product is not the protocol.
- **Pricing.** Flat design-partner fee on active technicians or work-order volume. Performance-based pricing later, only for outcomes we can attribute. Maturity ladder: advisory recommendations first, then delegated reversible actions.
- **Vision.** Bet: allocate one operator's scarce technician-hours well, every morning. Thesis: operators run on constrained resources in constant, invisible contention, and gaiia is the one platform positioned to see across them. Vision: the agentic decision layer for connectivity operators, where the surface of decisions grows with the trust and data it earns. BEAD milestones and M&A integration are later decisions on the same platform, not separate products.

## The two demo calls (one engine, opposite answers)
- **Robert (repair).** New, high-value, works from home, equipment fault confirmed after a clean network diagnostic. Value-at-risk roughly $750 to $1,000 (illustrative). Jumps the queue over a routine install. Send the original installer over the closer tech, because continuity protects a fragile new relationship.
- **Cass County (buildout).** TMAP milestone behind pace, illustrative draw exposure around $310,000 if it slips. Pull technicians off low-risk routine service while protecting the high-risk tickets (the Roberts). Counterintuitive, but the dollars say so.

## Hard questions and the answers (panel defense)
- **Isn't this Workforce, or the new Service Planning Dashboard?** The dashboard shows the day. Conductor decides it. Auto-assignment matches a tech to a ticket inside one queue. Conductor reasons across queues. Cass County is the proof: no assignment engine pulls crews off service for a grant deadline three counties over.
- **Couldn't a customer just build this in Workflows?** A sophisticated one could wire parts of it. The product is maintaining a trusted field-operations decision model: normalization, guardrails, incomplete-data handling, explanation, scenario testing, override learning. That is the hard part, and it is what they buy.
- **Why price it so low early?** Founding-partner pricing. Early, the data and the reference logos are worth more than the ARPU. Capture the proven value as it scales.
- **Does the AI make the call?** No. A deterministic model makes the call, so it is repeatable. The AI explains it. The human approves anything expensive.
- **Is it really standalone?** Yes. API-first, runs on any field-service stack. Faster to deploy and richer in context native on gaiia. Works anywhere, best on gaiia.

## Parked (build-stage, decide before sending)
- **Prototype node outage.** Kept in the prototype as a live, system-of-action closer. Cut from the memo to avoid an undeveloped third storyline. Decide whether to demo it live.
- **Live model toggle.** Recorded mode needs no setup and no key, and is the demo path. The live toggle is an optional proof that the engine is real.
- **Hosting plus a short README or landing screen** with architecture, assumptions and the demo path.
- **Voice line-edits some reviewers flag** (the located open, the competent Maria). Deliberately kept. The voice is a differentiator with a small writing-culture panel.

## Sources behind the claims
- Workforce gap of nearly 178,000 through 2032: Fiber Broadband Association.
- Two-thirds slowing or stopping builds: AlixPartners U.S. Fiber Consolidation Sentiment Index.
- M&A focus on operators under 500,000 passings, half under 100,000: AlixPartners.
- Texas Match Assistance Program: Texas Comptroller and Texas Broadband Development Office.
- Service Planning Dashboard and Q2 roadmap: gaiia newsroom, March 2026.
