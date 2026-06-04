# gaiia Conductor
### A decision engine for field operations.

**At a glance**

| | |
|---|---|
| Product | gaiia Conductor, a field-operations decision engine |
| Category | Decision intelligence, not scheduling |
| First customer | Regional fiber operators with constrained crews and fragmented, post-acquisition stacks |
| Problem | Repairs, installs and buildout commitments compete for the same technicians with no common economic priority |
| Promise | Direct each technician-hour to the highest-value feasible call, and prove why |

**Assumptions used for this proposal.** The operator is a regional fiber operator with about 40 technicians, a mixed operational stack following an acquisition, an active repair backlog, live installation demand and grant-backed buildout commitments. Customer names, project details and dollar figures are illustrative unless cited. TMAP is a real Texas program; the Cass County specifics are illustrative.

---

## 1. The customer problem: invisible contention

About 100 miles east of Dallas, bright and early each morning, Maria opens her board. She's a dispatch specialist, three years in, with a seasoned attitude that earns her peers' respect and her supervisor's trust. She's good at this. Here lies the problem: the hardest decision she makes all day, she makes blind, and without transparency or auditability.

Maria runs the field schedule for a regional fiber operator. About 40 technicians, in a footprint that doubled last year when a private-equity-backed parent folded in a neighboring network. It still feels like two companies stapled together. This morning her board shows 58 open work orders and 11 technicians who clocked in.

And those 58 aren't the same kind of work. Some are repairs: a customer's down, the SLA clock is running and there's a real chance they cancel if it drags. Some are new installs: orders waiting to turn into revenue. Some are buildout jobs: a grant-funded crew that needs a tech on-site today, or a state deadline slips and the matching money walks. Three kinds of work. Three different clocks. Limited resources. So which one waits?

It's the one question she answers every morning by gut. Given these people, these trucks, these tickets and some managerial guidance, which work wins? And every answer is a guess in the dark, because the three kinds of work don't even live in the same place. Repairs are in the ticket queue. Installs come out of checkout. Buildout sits in a tracker and a spreadsheet. Nothing puts them on one screen, fighting over the same crew. The way I see it, that is the real problem, and it's invisible contention: her work fights over the same people while living in systems that can't see each other, so nobody sees the fight until somebody's already lost.

And the losses don't even count the same way. A slipped repair is a canceled customer. A slipped install is revenue that shows up late, or never. A slipped milestone is grant money left on the table. Maria does that conversion in her head, at 7am, with no common yardstick, which is why the company never sees one problem. It sees three: a churn number, a revenue miss and a blown deadline, in three different departments, none traced back to the board where they were decided. Trace them back and it stops being an operations problem and turns into a money one, the kind a private-equity owner notices.

And it's acute now in a way it wasn't a few years ago. Maria can't hire her way out: the broadband industry faces a projected gap of nearly 178,000 construction and technician workers through 2032 [1]. She can't build her way out either: two-thirds of fiber operators are slowing or stopping new construction to protect unit economics [2]. Consolidation keeps bolting together networks that were never fully integrated, and the pressure is concentrated among sub-scale operators: nearly all surveyed industry leaders expect M&A to focus on companies under 500,000 passings, and half expect the most activity among operators under 100,000 [3]. When you can't grow your way out and can't hire your way out, one lever is left: get more out of the technicians you already have. That's the lever Maria pulls blind, every morning.

So the need is simple to say, and existing tools rarely meet it across systems: make the invisible fight visible, and settle it. Turn "which work wins?" from a 7am gut call into a decision you can defend, one that weighs every claim on a technician against what it costs to lose. Not another queue. Not a fourth system to check. Something that sees across all the work and makes the call with Maria, well enough that the best operators stop losing ground right when they're growing fastest.

## 2. The product: Conductor

To settle the fight, we'll build Conductor: a decision engine, not a smart schedule. It weighs every claim on Maria's crew against what each one costs to lose, and makes the call: who wins, who waits, and why. Repeatable, tunable, traceable.

Conductor is not a scheduling system and not a dispatch tool. It is the layer that decides where the next technician-hour protects or creates the most value, then hands execution back to whatever system runs the work. The work can live on gaiia, on a legacy platform, or on the half-integrated stack an operator inherits from an acquisition. The work can live anywhere. The decision is the product.

And the wedge is the decision itself. Each morning, Conductor recommends how to allocate the available technician-hours across repairs, installs and buildout commitments, with an explainable value-at-risk record for every trade-off that matters. You don't earn trust in a decision engine by handing it everything on day one. You earn it one call at a time, starting where the payoff is legible: the routine truck rolls that never needed to happen, the repair that should jump the queue, the install that can wait. Avoided truck rolls are the first number a CFO can see, so they lead the ROI case. But the product is not truck-roll triage. It is the allocation, and the surface grows from there: from which work wins the morning, to which work wins the week, to whether a buildout milestone is worth pulling crews for. Land the decision. Grow the decisions.

Here is how it makes the call, because "the AI decides" is not good enough for a decision this expensive. The recommendation comes from a deterministic scoring model with visible, tunable inputs: value-at-risk in dollars, weighed against deadline pressure, feasibility, relationship history and the operator's current focus. The model decides. The AI explains. The human approves. Every override creates a learning signal. Four layers, each with one job:

| Layer | Its job |
|---|---|
| Deterministic decision model | Applies constraints, scores value-at-risk, ranks the work and writes a structured decision record |
| Explanation layer (LLM) | Turns the record into plain-language reasoning, flags uncertainty and answers follow-up questions |
| Human operator | Approves, overrides or adjusts the high-impact calls |
| Learning loop | Captures overrides and their reasons, and proposes weight or guardrail changes for review, never silently |

Same inputs, same recommendation, every time, because the model makes the call and the AI writes the explanation, not the number. The dollar figure is not magic. It is a model you can argue with. The point from page one: her call used to live in her head, now it lives on the screen with the math attached, and it can be audited.

Conductor also knows where to stop. It can invoke cheap, reversible actions through the operator's existing tools: request a remote diagnostic, re-sequence a low-risk queue or draft a customer message. It does not roll a truck or commit a technician's day without a human approval. The rule is simple: automate the reversible work, require a human for the expensive, hard-to-undo calls.

On how it connects: Conductor is an API-first decision service. Native inside gaiia it uses the platform's existing customer, network, inventory and workforce context with almost no setup. On a mixed or legacy stack, a narrow contract takes work demand, technician capacity, operating constraints and business commitments, and returns a prioritized plan with a traceable decision record. It also exposes an MCP adapter, so an operator's own AI tools can request a recommendation or pull the reasoning behind a call: you bring the model of choice, we bring the logic. The product is not the protocol. The product is the reliable decision.

So the edges, because picking them matters as much as picking the center. Conductor does not replace the scheduler or optimize routes; the execution layer still creates, routes and closes the work. It does not predict churn; it consumes a churn signal. Conductor is the focused decision surface where Maria reviews the trade-offs that matter, approves the high-impact calls and records overrides before handing execution back to the systems already running the day. One job, done well, that grows into more. That is the bet.

## 3. A Tuesday morning: Robert and Cass County

Two calls from Maria's board, both decided by the same engine, landing in opposite directions. That contrast is the point: one framework, two recommendations that feel different and are both defensible.

**Robert.** A ticket comes in. Robert's Wi-Fi keeps dropping during work hours. He works from home, he's on the 2 Gbps plan ($90/mo) and he's five months in. This kind of ticket is rare for this operator. Conductor requests a remote diagnostic first, and every network check passes clean. So this is not the network. It reads as customer-premise equipment, and equipment means a truck. Conductor does not roll it automatically. It recommends, and shows why.

Then it does the math Maria does in her head. Robert is five months in, not sticky yet, on the top-tier plan, working from home, so an outage hits his livelihood. Mishandled, his odds of leaving jump. In dollars: a customer worth an illustrative $5,000 in lifetime value, with maybe $750 to $1,000 of that at risk on this one ticket, roughly the cost of a truck roll. The competing job, a routine install, can slip a day at low cost. So the "small" repair outranks the install. And Conductor sends Shari, the original installer, over David, who is closer, because for a nervous new work-from-home customer a familiar face is worth the extra drive. A great dispatcher makes that call on instinct. Conductor makes it on purpose, and shows the reasoning.

**Cass County.** A different fight. The operator has a buildout supported by the Texas Match Assistance Program [4]. For this illustrative scenario, the next project draw depends on completing a delivery milestone, and that milestone is behind: about 88% complete, roughly 50 installs left and four weeks to the deadline. At the current pace, it misses. And missing it does not cost an annoyed customer. It costs the draw.

So Conductor does something that looks wrong until you see the dollars. It pulls technicians off routine service work and onto the buildout, because the money on that deadline dwarfs the cost of a few service calls slipping a few days. A human's gut says live customers come first. Conductor says: not when there is grant money on a clock. The guardrail that keeps it from being blunt: it protects the high-risk service tickets, the Roberts, and pulls only from low-risk routine work, with reschedule messages drafted for the customers it moves. Same engine as Robert's ticket. Opposite-feeling answer, because the value-at-risk came out different.

Here is how the score compares, so it reads as a model and not a hunch:

| Factor | Robert (repair) | Routine install | Cass County (buildout) |
|---|---|---|---|
| Value at risk | $750 to $1,000 (churn on a new high-value account) | ~$60 (one-day slip) | illustrative modeled exposure ~$310,000 if the milestone slips |
| Deadline pressure | High (active outage, livelihood) | Low | High (4 weeks, behind pace) |
| Feasibility | Original installer available | Several techs available | Drop-qualified crew available |
| Reversibility of delay | Low | Medium | Low |
| Confidence | Medium | High | Medium |
| The call | Prioritize, dispatch Shari | Defer one day | Reallocate low-risk capacity |

The dollar figures are illustrative, and shown as ranges where the model is uncertain. The point is not the precision. It is that the call is explainable, and Maria can change an input and watch it move.

## 4. Why gaiia, why standalone

Fair challenge. gaiia already builds Workforce, and in March 2026 shipped a Service Planning Dashboard whose opening line is almost Maria's morning, with a Q2 roadmap pointing at smarter auto-assignment and zero-touch work orders [5]. Its Workflows product can already orchestrate actions across systems. So why is Conductor a product, and not the next Workforce feature or a Workflow template?

Because each of those does a different job, and Conductor is the missing one.

| Product | Role |
|---|---|
| Workforce | Plans and executes field work |
| Workflows | Orchestrates actions across systems |
| Conductor | Applies a packaged economic decision model across competing work |

Workforce plans and executes. Workflows wires up conditions and actions. Conductor is the opinionated decision model in the middle: it normalizes unlike work into one value-at-risk yardstick, enforces the operating guardrails, handles incomplete data, explains the call, tests scenarios and learns from overrides. A sophisticated operator could try to assemble parts of that in Workflows, the way a sophisticated team could build parts of most software they buy. The reason to buy Conductor is that the hard part is not wiring conditions. It is maintaining a trusted field-operations decision model. The dashboard shows the day. Conductor decides it.

And the standalone case is architectural, not a slogan. Conventional assignment engines are built to match a technician to a work order inside one queue, not to compare a churn-risk repair against a grant deadline three counties over. Conductor reasons across the queues, over a narrow contract any stack can call. It works with any field-service stack, and it gets faster to deploy and richer in context when it runs natively with gaiia.

Who buys it:

| Role | Person | Value |
|---|---|---|
| Daily user | Dispatcher or field-operations lead | Faster, defensible prioritization, and an hour of morning triage back |
| Buyer | VP Operations, COO or GM | Better utilization, fewer preventable service failures, less manual planning |
| Economic sponsor | CFO, CEO or operating partner | Protected recurring revenue, lower operating cost, decisions they can audit |

The beachhead is the regional fiber operator on a fragmented post-acquisition stack, because it feels every part of this at once: constrained crews, rising margin expectations and operational decisions that have to hold up to scrutiny. Win there, and the same engine travels.

## 5. MVP, metrics and the learning plan

The MVP is one screen: a morning control tower that ranks the competing work, recommends how to allocate the available crew and explains each trade-off. It simulates one remote diagnostic to make Robert's call concrete, but the diagnostic is a signal Conductor consumes, not a capability it owns. Calix and others already provide it [6]. The first slice is the allocation decision, nothing more.

How we'll know it works, as a ladder rather than a single number:

| Level | Metric |
|---|---|
| Adoption | Recommendations reviewed, accepted and overridden |
| Workflow | Morning triage time, manual schedule changes avoided |
| Operations | Preventable truck rolls, SLA breaches, backlog age, utilization |
| Financial | Cost avoided, revenue accelerated, estimated revenue protected |
| Long term | Churn reduction, customer lifetime value |

We lead with adoption and operational metrics, because retained revenue is real but hard to attribute cleanly early. We measure it. We do not pretend to prove it on day one.

A decision engine is only worth what the first deployments teach us, so the design-partner plan is built around the questions that gate scale:

| Question | How we test it | Decision it informs |
|---|---|---|
| Do dispatchers trust the call enough to use it? | Acceptance and override rates, plus interviews | Explanation design and approval guardrails |
| Which inputs actually improve the ranking? | Recommendation quality with and without each data source | Integration roadmap |
| Where does it create measurable value first? | Triage time, preventable rolls, SLA breaches, displaced work | Packaging and pricing |
| Which calls should stay advisory? | Override reasons and operational risk | Automation boundaries |
| Can it work on a fragmented stack? | One gaiia-native pilot, one mixed-stack pilot | The standalone contract |

## 6. Business model and risks

The model starts simple. Design partners pay a flat annual fee based on active technicians or work-order volume, and we measure realized value alongside them. Performance-based pricing comes later, and only for outcomes we can attribute reliably. The packaging principle underneath it is insight versus action: start with advisory recommendations, prove the value with design partners and charge more as operators let the system take the reversible actions itself.

On truck-roll economics, the cost of a roll varies by operator, geography and issue type, so we model it as a range, not a single number. Even a modest reduction is meaningful at scale, and the ROI case is shown with low, base and high assumptions rather than one hero figure.

The risks worth naming, and the answer to each:

| Risk | Response |
|---|---|
| Overlap with the Workforce roadmap | Conductor is the packaged decision model, not a scheduler. Workforce executes, Workflows orchestrates, Conductor decides. |
| Poor source data | Show missing inputs and confidence openly. Never hide uncertainty behind a clean number. |
| Wrong economic assumptions | Operator-tunable weights, guardrails and scenario testing. The model is theirs to shape. |
| Dispatcher distrust | Human approval on every expensive call. Capture overrides and their reasons, and learn from them. |
| Local operating rules | Hard constraints (appointment promised, skill required) held separately from soft economic preferences. |
| Integration burden | Start gaiia-native. Offer a narrow API and MCP contract for standalone adoption. |

## 7. Where it goes

Conductor is the first move, not the whole game. The bet is narrow on purpose: allocate one operator's scarce technician-hours, well, every morning. That is enough to earn trust in a decision engine, because the payoff is measurable.

The bet rests on a bigger thesis. Operators run on constrained resources in constant contention, not just technicians but capital, capacity and attention, and almost all of it is invisible because each piece lives in its own system. gaiia is the one platform positioned to see across it, so gaiia can build agents that don't just track the trade-offs. They make them.

That is the vision: gaiia becomes the agentic decision layer for connectivity operators, where the surface of decisions Conductor owns grows with the trust and the data it earns. Technician-hours first, because they are measurable. The same engine later allocates other scarce resources: the milestones a BEAD-funded operator has to hit, the choices an acquirer faces when two networks become one. Those are not separate products. They are later decisions on the same platform. We picked the wedge that earns the right to all of them.

---

## Appendix

**Prototype.** A working, interactive control tower. Maria opens the morning plan. Robert's repair ticket arrives and a routine install moves. The Cass County milestone goes from on-track to at-risk and low-risk capacity reallocates without displacing Robert. Maria overrides one call, records the reason and the plan recalculates. The recommendation comes from a deterministic scoring model with visible inputs. An LLM writes the plain-language explanation. It opens with no setup and no key, with a cached fallback so the demo never breaks. [hosted link]

**How AI built this.** AI was the research partner (market and program grounding, source-checking), the thinking partner (pressure-testing the boundary and the wedge), the builder (prototype scaffolding, the mocked dataset, the explanation layer) and the editor (tightening to voice). The product deliberately separates the deterministic decision from the generative explanation: AI adds speed and clarity without hiding the operating logic.

**Notes.**
1. Fiber Broadband Association, broadband market workforce needs: a projected gap of nearly 178,000 construction and technician workers through 2032. https://fiberbroadband.org/resources/broadband-market-workforce-needs/
2. AlixPartners, U.S. Fiber Consolidation Sentiment Index (2026): about two-thirds of operators slowing or stopping new builds to protect unit economics. https://www.alixpartners.com/media/55tfcho2/us-fiber-consolidation-sentiment-index_tmt02sig2026.pdf
3. AlixPartners, U.S. Fiber Consolidation Sentiment Index (2026): nearly all respondents expect M&A to focus on operators under 500,000 passings; half expect the most activity among operators under 100,000. https://www.alixpartners.com/media/55tfcho2/us-fiber-consolidation-sentiment-index_tmt02sig2026.pdf
4. Texas Comptroller / Texas Broadband Development Office: Texas Match Assistance Program (TMAP), state match alongside federal BEAD funding for last-mile deployment. https://comptroller.texas.gov/about/media-center/news/20250709-texas-comptrollers-office-now-seeking-grant-applications-for-the-deployment-of-last-mile-broadband-service-to-eligible-locations-in-texas-1752006717649
5. gaiia, Workforce Service Planning Dashboard (March 31, 2026): morning triage and utilization view, with a Q2 2026 roadmap for smarter auto-assignment and movement toward zero-touch work orders. https://gaiia.com/newsroom/workforce-service-planning-dashboard
6. Calix: network and field-service signals used to reduce unnecessary truck rolls. https://www.calix.com
