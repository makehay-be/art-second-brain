---
name: week-start
description: "Looks ahead at the week over the modules that are on: focus points from last week, what is due, the place in the PI and the planned shares of time. Reads only. Use when the user says 'start my week', 'plan my week', 'what is my focus this week', or runs /asb-rhythm:week-start."
argument-hint: "[a date in the week]"
---

# Week start

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/rhythm.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.

## Steps

This skill only reads: no pause, and it changes no note. Show the steps one after the other in one answer.

| Step | Only when | What to do |
|---|---|---|
| Focus | always | Read the weekly note of the week **before** (journal folder, `YYYY/YYYY-Www.md`) and show its focus points. No note: say so and name `/asb-rhythm:week-close`. Never show the focus points of another week in its place |
| Due | always | `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py collect --vault ${CLAUDE_PROJECT_DIR} --date <the Sunday of the week>` (not `--week`, which leaves out what is waiting since earlier weeks): from its rows, the actions that are overdue or due by that Sunday, then everything that is waiting, whenever it was written. Take both from this output only, not from the conversation |
| Place in the PI | `modules.pi-cadence` | `asb-pi-cadence:status` |
| Planned time | `modules.time` | The shares in `Time-plan.md` in the meta folder. No shares: leave the step out |

