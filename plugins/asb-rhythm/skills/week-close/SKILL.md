---
name: week-close
description: "Closes the week in a fixed order over the modules that are on: sweep the markers, write the weekly note, compare planned and actual time, and offer a picture of the week. Use when the user says 'close my week', 'week close', 'end of the week routine', or runs /asb-rhythm:week-close."
argument-hint: "[a date in the week]"
---

# Week close

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/rhythm.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.

## Steps

The week is the current one unless the user names a date; pass it to every step.

| Step | Only when | What to run |
|---|---|---|
| Markers | always | `asb-journal:sweep` |
| Weekly note | always | `asb-journal:weekly` |
| Planned versus actual | `modules.time` | `asb-time:report` for the week. With the ledger module it also reports the accounts |
| Picture | `modules.time` | Offer it in one line. On a yes: `asb-time:show` for the week |

