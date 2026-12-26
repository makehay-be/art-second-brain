---
name: day-start
description: "Starts the day in a fixed order over the modules that are on: daily note with due actions, meetings and free slots, a focus block, and the place in the PI. Use when the user says 'start my day', 'morning routine', 'day start', or runs /asb-rhythm:day-start."
argument-hint: "[YYYY-MM-DD]"
---

# Day start

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/rhythm.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.

## Steps

The day is today unless the user names one; pass it to every step.

| Step | Only when | What to run |
|---|---|---|
| Daily note | always | `asb-journal:daily` without text: the note, and what is overdue, due and waiting |
| Meetings | `modules.connector-calendar` | `asb-connector-calendar:day`: meetings and free slots, headings in the note after a yes |
| Focus block | `modules.connector-calendar` and `levels.calendar` is 3, and there is a free slot | Ask whether to block it, name the slot, and end your turn. On a yes: `asb-connector-calendar:focus`. No calendar tool that creates events in this session: say that in one line with the slot, and ask nothing |
| Place in the PI | `modules.pi-cadence` | `asb-pi-cadence:status` |

