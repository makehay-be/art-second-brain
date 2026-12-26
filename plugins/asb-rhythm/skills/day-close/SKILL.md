---
name: day-close
description: "Closes the day in a fixed order over the modules that are on: process meetings, book the time, show the total, and sweep today's markers. Use when the user says 'close my day', 'wrap up my day', 'end of day', or runs /asb-rhythm:day-close."
argument-hint: "[YYYY-MM-DD]"
---

# Day close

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
| Meetings not processed | `modules.meetings` | Read the daily note. A heading under `## Meetings` with nothing below it but an `Attendees:` line or a `booked` link is not processed. Name them and ask for the notes; for each the user has notes of: `asb-meetings:process`. No notes: leave it |
| Time | `modules.time` | `asb-time:book` for the day, which proposes the meetings that are not booked. Then `asb-time:report` for that day: the total and any problem |
| Markers | always | `asb-journal:sweep` with that day. Put only the lines of that day in its table, and say in one line how many older ones are still open |

