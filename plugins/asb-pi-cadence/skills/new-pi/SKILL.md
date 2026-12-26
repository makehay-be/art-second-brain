---
name: new-pi
description: "Adds a Program Increment (PI) to the calendar of the vault: one note per PI with a table of its iterations and their dates, five iterations of two weeks with the last one for Innovation and Planning unless the user says otherwise. Extends a PI note that already exists. Use when the user says 'add the next PI', 'PI 3 starts on Monday 5 April', 'set up our iterations', 'the train uses sprints of three weeks', or runs /asb-pi-cadence:new-pi."
argument-hint: "<PI name> <start date> [number and length of iterations]"
---

# New PI

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module pi-cadence --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder names from the JSON.

## Step 1: collect

- **Name** of the PI, as the train calls it. Look at the names the vault already uses: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pi_calendar.py status --vault ${CLAUDE_PROJECT_DIR}` (key `known`).
- **Start date**: the first day of the first iteration. Turn a relative date ("Monday after next") into a date and name it.
- **Never guess** the name or the start date; ask. Do not invent the number or length of iterations either: without them, the proposal below applies.

## Step 2: propose

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pi_calendar.py add --name NAME --start YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}`

Add `--iterations N`, `--weeks N` or `--no-ip` as the user says. This writes nothing.

- `note: exists`: the PI has a calendar already. Show its table and stop; the user changes dates in the note.
- `overlaps` not empty: name those PIs before asking. Empty: no **calendar** overlaps; do not say that there are no other PIs.
- `without_calendar` not empty: the vault has these PIs without iterations. Name them in one line and offer to add their calendar afterwards.
- `start_day` is a weekend day: say so in one line.

## Step 3: pause

Show the table of iterations (iteration, start, end), the note it goes in and whether it is new (`create`) or gets the table added (`extend`). Name the links that the PI area note gets (`hub_links`), when there are any. Say that the last iteration is for Innovation and Planning (IP) when it is, and that dates can be changed now or later in the note, for example around holidays. Ask for consent.

## Step 4: write

The command of step 2 with `--write`. When the user changed single dates, `Edit` the table in the note afterwards and check with `pi_calendar.py status` that `problems` is empty.

Wrap up: the note, the first and last day. Next step: `/asb-pi-cadence:status`, or `/asb-role-po:pi-objectives draft NAME` when the product owner role is on.
