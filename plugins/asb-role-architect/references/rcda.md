# Risk- and cost-driven architecture: working notes

Risk- and cost-driven architecture (RCDA) treats architecture as **a set of decisions taken to control risk and cost**, made just in time and in the open. This note is a practical summary for the `rcda` skill, in the suite's own words.

## Core ideas

- **Architecture is decisions.** The architect's output is a stream of decisions, each recorded with its reasons, not a single big design.
- **Risk and cost decide what is architectural.** A concern is architectural when getting it wrong is expensive or risky. Everything else is left to the teams.
- **Just in time.** Decide at the *last responsible moment*: late enough to know more, early enough that options are still open. That moment is the **critical date**.
- **Economic framing.** Risk and cost are expressed in money and time, as orders of magnitude, so that business stakeholders can weigh them against features.

## A concern (mode concern)

1. **Phrase it as a question** without a solution in it: "How do we keep order data consistent when the warehouse system is offline?" not "We need an event bus."
2. **Failure scenarios.** What goes wrong if we decide badly or not at all? For each: likelihood (low/medium/high) × impact (order of magnitude in money or delay).
3. **Risk** = the weighted sum of the scenarios, as an order of magnitude. **Cost** = what addressing it costs, as an order of magnitude.
4. **Critical date**: the latest date at which the decision can still be taken without losing options or causing delay. Look for it in external deadlines (contracts end, platforms go out of support, release dates).
5. **Approach**: decide now, investigate first (a spike or prototype), or defer to the critical date.
6. **Decision level**: team (local, reversible), train (crosses teams), or enterprise (crosses trains or is costly to reverse).

## A decision (mode decide)

1. **Criteria**, derived from the concern: the risks to reduce, the cost to stay within, the quality attributes at stake.
2. **Options**: at least two. Always include **doing nothing** (the baseline) and **one outside the box** (a different framing, not a variant of the favourite).
3. **Trade-off table**: options × criteria. Count each risk once. Mark estimates as estimates.
4. **Decision story** in one sentence: "Because of <concern>, and given <key constraint>, we chose <option> over <runner-up>, accepting <main downside>."
5. **Heavy decisions** (costly to reverse, train level or above) get an ADR, with a **revisit when** condition.

## A review (mode review)

Five questions to check someone else's decision or design text:

1. Is the concern clear, and is it stated as a problem rather than as a solution?
2. Are risk and cost made explicit, with their basis?
3. Were real alternatives considered, including doing nothing?
4. Is the timing justified: why decide now, and what is the critical date?
5. Is the decision communicated so that the people affected understand what changes for them?

Feedback for the author: strengths first, at most five points, phrased as questions, no score and no internal codes.

## Technical debt (mode debt)

Frame debt as an investment decision:

| Entry | Meaning |
|---|---|
| Maintenance saving | interest paid today: extra effort per change, incidents, slow onboarding |
| Risk reduction | the failure scenarios that repaying the debt removes |
| Principal | the cost of repaying it |
| Postponed features | what the teams will not build while repaying |

With an order of magnitude or an owner per entry, the result can feed a weighted-shortest-job-first (WSJF) prioritisation next to features.
