---
name: daily
description: "Creates or opens today's daily note from the vault template, shows the open actions, and adds what the user says as notes or marked lines (action, candidate, waiting-for, decision, question, risk, fact). Use when the user says 'start my day', 'open my daily note', 'note that we decided', 'add an action', 'I am waiting for', 'log this risk', or runs /asb-journal:daily."
argument-hint: "[YYYY-MM-DD] [text to add]"
---

# Daily note

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.
Read `Journal-conventions.md` in the meta folder: the vault's copy defines the markers.
The letters are the `markers` object in the JSON; below, a marker is named (`action`, `fact`, …) and you write it as `#` plus its configured letters.

## Steps

1. **Create or find the note:**
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py new --vault ${CLAUDE_PROJECT_DIR} [--date YYYY-MM-DD]`
2. **Text given?** Add it with `Edit`:
   - classify each item with the markers of `Journal-conventions.md`; unmarked thoughts go under `## Notes` or `## Reflections`;
   - `action` only when there is a due date or a planned moment, under `## Actions`; otherwise `candidate`;
   - give every `fact` a subtype from the same note; unsure: leave it bare;
   - keep the user's words; never invent an owner or a date.
   Adding what the user just said needs no pause. Say which marker each line got.
3. **No text?** Run `journal.py collect --vault ${CLAUDE_PROJECT_DIR} [--date …]` and show: actions that are overdue or due today, then other open actions, then what you are waiting for. Do not copy them into today's note.

Wrap up: the note, what was added, and the first action that is due.
