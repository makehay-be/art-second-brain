---
name: focus
description: "Creates a focus block in the user's own calendar, in a free slot and only after the user agreed to the exact block. No attendees, and never a change to an existing event. Use when the user says 'block time for this', 'plan a focus block', 'reserve two hours tomorrow', or runs /asb-connector-calendar:focus."
argument-hint: "[what] [duration] [day]"
---

# Focus block

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/writes.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module connector-calendar --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

## Steps

1. **What, how long, which day.** Ask only what is missing.
2. **Free slots**: get the events as in step 1 of the `day` skill and run `agenda.py day`. The block must lie inside a free slot, unless the user names a time and accepts the overlap you show.
3. **Below level 3**, or without a tool that creates events: give title, day, start and end so the user can add it, and stop.
4. **Pause.** Show the block: calendar (the user's own, main one unless they name another), title, date, start, end, time zone, shown as busy, no attendees, no description unless the user gave one. Ask for a yes.
5. **Create** exactly that event. No attendees, no invitations, no video link. Never change, move or delete an existing event, also not to make room.
6. **Log**: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/write_log.py --system calendar --action "created focus block '<title>' <date> <start>-<end>, id <id>" --vault ${CLAUDE_PROJECT_DIR}`

Wrap up: the block that was created, and that removing it is done in the calendar.
