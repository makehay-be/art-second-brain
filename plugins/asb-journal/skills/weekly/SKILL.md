---
name: weekly
description: "Writes the weekly note: what happened this ISO week, the open actions as links, the decisions, risks and questions, and the focus for next week. Use when the user says 'weekly review', 'wrap up my week', 'what did I decide this week', or runs /asb-journal:weekly."
argument-hint: "[a date in the week, default today]"
---

# Weekly note

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.
Read `Journal-conventions.md` in the meta folder: the vault's copy defines the markers.
The letters are the `markers` object in the JSON; below, a marker is named (`action`, `fact`, …) and you write it as `#` plus its configured letters.

## Steps

1. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py collect --week --vault ${CLAUDE_PROJECT_DIR} [--date YYYY-MM-DD]`
   gives all open actions up to the end of that week, and the open markers of that week.
2. Read the daily notes of the week for the summary.
3. **Pause.** Propose: up to six lines looking back, the open actions, decisions, risks and questions, and at most three points for next week.
   **Every item appears once.** What is listed under open actions or under decisions, risks and questions is not repeated in looking back, which holds only the rest (progress, facts, what you are waiting for).
4. **Write** after consent:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py new --weekly --vault ${CLAUDE_PROJECT_DIR} [--date …]`, then `Edit` the sections.
   Every line taken from a daily note is written as a **link to that note** (`[[YYYY-MM-DD]]`) plus the text, **without its marker** and never as a second checkbox. Otherwise the next sweep counts it twice.
   The note already exists and has content: update it, do not overwrite.

Wrap up: the note, and suggest `/asb-journal:sweep`.
