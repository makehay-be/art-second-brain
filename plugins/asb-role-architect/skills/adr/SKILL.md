---
name: adr
description: "Writes an architecture decision record (ADR) in the vault: finds the next free ADR number, fills the ADR template (context, options including doing nothing, decision, consequences, revisit-when) from the conversation or a consideration note, and links it to the project or area it serves. Can also supersede an earlier ADR. Use when the user says 'write an ADR', 'record this decision', 'make a decision record for', 'this supersedes ADR 12', or runs /asb-role-architect:adr."
argument-hint: "<decision or source note> [supersedes ADR-NNN]"
---

# ADR: record a decision

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --role architect --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

## Steps

1. **Source.** The argument is the decision in words, or a note (a consideration, project hub, meeting note) that holds the reasoning. Read it. No source: ask what was decided and why.
2. **Number.** List `<resources>/ADR/ADR-*.md`; the new number is the highest plus one, three digits (`ADR-007`). Name: `ADR-NNN-<kebab-name>`, where the name says *what* was decided, not the problem.
3. **Fill the template** `<meta>/Templates/_tmpl-adr.md` (the vault's copy):
   - **Decision** in one sentence: we decided X, for Y, accepting Z.
   - **Context**: the forces, constraints and deadline. What happens if nothing is decided.
   - **Options**: at least two, and always *do nothing*. Pros and cons per option; do not count the same risk twice.
   - **Consequences**: what gets easier, what gets harder, what must now happen.
   - **Revisit when**: a concrete, observable condition. Never leave it empty.
   - Frontmatter: `status` = the configured `active` value when accepted, `idea` while proposed; `decided` = the decision date; `up` = the project or area it serves; `supersedes` when it replaces an older ADR.
4. **Gaps.** Do not invent facts. Mark what is missing as a question in the note and list it for the user.
5. **Pause.** Show name, frontmatter and the decision sentence; list the gaps. Ask for consent.
6. **Write** the ADR. If it supersedes an older ADR: set the older one's status to `archived` and add one line at its top: `> [!warning] Superseded by [[ADR-NNN-…]]`. Change nothing else in the old ADR.

Wrap up: name, status, open gaps. Offer to link the ADR from the project hub or area note.
