---
name: status
description: "Says where the train is: which Program Increment (PI) and iteration today or another date falls in, the day within it, what is left, and what comes next. Reads only. Use when the user says 'which iteration are we in', 'how many days until the end of the PI', 'where are we', 'when does the IP iteration start', or runs /asb-pi-cadence:status."
argument-hint: "[YYYY-MM-DD]"
---

# PI status

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module pi-cadence --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

This skill only reads: no pause, and it changes no note.

## Step 1: calculate

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pi_calendar.py status --vault ${CLAUDE_PROJECT_DIR}`, with `--date YYYY-MM-DD` for another day. Use the numbers of the script; never count days yourself.

## Step 2: answer

Answer the question asked first, in a few lines.

- **Inside an iteration**: PI and iteration, "day N of M", the end date of both, what is left in days and weekdays, and the next iteration. Weekdays are Monday to Friday; public holidays are not taken into account, so say that once when you give weekdays.
- **No iteration** (`iteration` empty, `pi` set): between two iterations; name both.
- **No PI** (`pi` empty): name the PI before and the one after. `known` empty: name `/asb-pi-cadence:new-pi`.
- `without_calendar` not empty and it matters for the question: name those PIs as having no iterations yet.
- `problems` not empty: name each one; a PI with an error in its table is left out.
- Other dates of a PI ("when does the IP iteration start"): read the table in its note (`pi.path`).
