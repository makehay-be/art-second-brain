---
{{kit:field:title}}: "RCDA"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:resources}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Risk- and cost-driven architecture (RCDA)

> [!abstract] Architecture as decisions that control risk and cost
> A method for deciding what is architectural, when to decide it and how to explain it. `/asb-role-architect:rcda` applies it in the note that carries the question.

## Core ideas

- **Architecture is decisions**, each recorded with its reasons.
- **Risk and cost decide what is architectural.** A concern is architectural when getting it wrong is expensive or risky.
- **Just in time.** Decide at the last responsible moment: the **critical date**.
- **Economic framing.** Risk and cost are orders of magnitude in money and time, so that business stakeholders can weigh them.

## The four modes of the skill

| Mode | Use it to | Result |
|---|---|---|
| `concern` | turn a worry into a question | failure scenarios, risk, cost, critical date, decision level |
| `decide` | choose | criteria, options including doing nothing, trade-off table, one-sentence decision story |
| `review` | check someone's decision or design text | a briefing for you and, apart from it, feedback for the author |
| `debt` | make the case for technical debt | saving, risk reduction, principal, postponed features |

## Sources

This note is a summary in our own words. RCDA was developed at CGI.

- E. R. Poort and H. van Vliet, [RCDA: Architecting as a risk- and cost management discipline](https://research.vu.nl/en/publications/rcda-architecting-as-a-risk-and-cost-management-discipline/), Journal of Systems and Software, 2012.
- CGI, [RCDA white paper](https://cgi.com/sites/default/files/2021-06/cgi-rcda-white-paper.pdf).
