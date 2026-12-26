---
name: show
description: "Draws booked time as a picture in the note: a day as a timeline in the daily note, an ISO week as a treemap in the weekly note. The picture is an SVG file in the vault, so Obsidian needs no plugin for it. Use when the user says 'show my day', 'draw my week', 'timeline of today', 'treemap of last week', 'update that picture', or runs /asb-time:show."
argument-hint: "[day or week] [YYYY-MM-DD]"
---

# Show booked time

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module time --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

## Step 1: look

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py draw --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}`

- A day, default today: a timeline. A week: add `--week`; any date in that week will do. The user asks for both: do both, with one pause.
- Another period: only days and weeks have a note to show a picture in. Say so, and offer the weeks or `/asb-time:report`.
- Take the date as the user gave it, also when it is in the future: do not question it.
- This writes nothing. It tells what is there:
  - `minutes` is the total in the picture: the time booked that day, or the time **worked** that week. `not_worked_minutes` above 0: name that time apart, it is booked too.
  - `minutes` is 0: nothing to draw. Say so, suggest `/asb-time:book`, and stop.
  - `shown_in_note` true: the user agreed earlier. Skip step 2 and the edit in step 3.

## Step 2: pause

Read the note first when it exists, so that you can say what is there. In one message: the picture file, the note that will show it and where (`note`, `embed`), and the total. Name the heading only when you will add it. `note_exists` false: say that the note will be created too. Ask for consent.

## Step 3: write

1. Run the command of step 1 with `--write`.
2. `note_exists` false: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py new --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}`, with `--weekly` for a week.
3. `Edit` the note: add the `embed` line as it is, on a line of its own with an empty line above it.
   - Daily note: at the end of the section `## Time`, after the last booking.
   - Weekly note: under a heading `## Time` at the end of the note. Add the heading when it is missing.
4. Set `updated` on the note when you changed it.

Never change the SVG file by hand: the next picture replaces it.

Wrap up: the note, the total, and the lines in `left_out`, which are not in the picture because they are not valid bookings. Next step: `/asb-time:report` for the numbers against the plan, or `/asb-time:book` when a line must be corrected; that skill draws the picture again by itself.
