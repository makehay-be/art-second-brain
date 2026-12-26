---
name: rcda
description: "Puts an architecture question into risk- and cost-driven form and writes the result in the note that already carries the question (consideration, project hub, ADR). Four modes: 'concern' turns a trigger into an architectural concern phrased as a question, with failure scenarios, risk and cost as orders of magnitude, a critical date and the decision level; 'decide' adds criteria, at least two options (including doing nothing and one outside the box), a trade-off table and a one-sentence decision story, plus an ADR for heavy decisions; 'review' checks a colleague's decision or design text against five questions and returns feedback the author can receive; 'debt' frames technical debt as a business case. Never invents numbers. Use when the user says 'what is the risk and cost of this concern', 'make a decision story', 'is this trade-off complete', 'review this design decision', 'business case for this technical debt', or runs /asb-role-architect:rcda."
argument-hint: "<concern|decide|review|debt> <question or note>"
---

# RCDA: risk- and cost-driven architecture

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/rcda.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --role architect --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

> [!danger] Three hard limits
> 1. **No invented numbers.** Risk and cost are orders of magnitude, labelled *estimate, to validate*, and only with a stated basis. Without a basis, write who can deliver the number.
> 2. **Text for outside readers carries no vault codes and no wikilinks.**
> 3. **No writes to external systems.** The vault note is the deliverable.

## Step 0: parse the argument

The mode is the first word. Missing: infer it from the question, say which mode you chose; ask if in doubt. Missing question: ask for it.

## Step 1: find the carrier

Where does the question already live? Search for a project hub, consideration or ADR on the subject. **No new note when a carrier exists.** None: propose a consideration under the matching project (or an idea note), and ask.

## Step 2: run the mode

Follow `references/rcda.md`. Never skip:

- **concern**: the concern as a **question**, without a solution; failure scenarios with likelihood × impact; the **critical date** (when the decision must be taken at the latest); the decision level.
- **decide**: at least two options, including *do nothing* and one outside the box; no double-counting of risk; a decision story in one sentence; for a heavy decision an ADR (hand over to `/asb-role-architect:adr`), always with *revisit when*.
- **review**: two outputs, **never mixed**: a briefing for the user (may use vault context) and feedback for the author (no codes, at most five points, strengths first, phrased as questions, no score). It is help, not grading.
- **debt**: the four entries (maintenance saving, risk reduction, against principal and postponed features), each with an order of magnitude or an owner. Without a critical date, finding that date is the first action.

## Step 3: pause

Before writing, show: what goes where (carrier + section), every number with its basis or owner, and the decision level with your recommendation. Ask for consent.

## Step 4: write

In the carrier, as a section `## RCDA: <mode>` (or the matching section if one exists). When `<resources>/RCDA/RCDA.md` exists, the first line under the heading is `Method: [[RCDA]]`, so that a reader of the note can look the method up; text for outside readers leaves it out. The note is missing: say once that the role setup adds it. Risk, cost and critical date go in a table in the body, not in new frontmatter fields, unless the vault's Conventions define such fields.

Wrap up: what was written, which numbers someone else must deliver, and which forum should take the decision.
