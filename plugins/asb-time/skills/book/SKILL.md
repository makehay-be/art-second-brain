---
name: book
description: "Books time in the daily note: turns what the user says into one line per booking with a time range or duration, a project or area, an optional work item and an optional link to the meeting or note it was about. Proposes the meetings of the day that are not booked yet, and corrects or completes existing bookings, after consent. Use when the user says 'book this', 'log my time', 'I worked on X from nine to ten', 'fill in my hours for yesterday', 'book my meetings', 'correct that booking', or runs /asb-time:book."
argument-hint: "[what you did and when] [YYYY-MM-DD]"
---

# Book time

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module time --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.

## Step 1: collect

1. **Day**: from the user's words, default today. Name the date when it is not today, and do not question a date in the future.
2. **Meetings**, only with `modules.meetings` or `modules.connector-calendar` true: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py meetings --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}` lists the meetings in the daily note.
   - `booked` is not empty: done, do not propose it.
   - `maybe_booked` is not empty: offer to add the link to that booking, and propose no second one.
   - Neither: propose a booking for it. `ambiguous` true: the link would go to the first heading with that text, so ask to change one of them first.
3. **What and when**: from the argument. Nothing given: propose the open meetings of point 2. None of those either: ask.
   The user named specific work: book that, and mention open meetings in one line.
4. **Targets**: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py targets --vault ${CLAUDE_PROJECT_DIR}` lists the projects and areas. Read the hub note of a candidate when its name does not say enough, and look at how similar work was booked in recent daily notes.

5. **Accounts**, only with `modules.ledger` true: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ledger.py overview --vault ${CLAUDE_PROJECT_DIR}` gives the accounts and, per account, its projects and areas.

## Step 2: propose

One line per booking:

```markdown
- 09:00-10:30 What was done [for:: [[Project or area]]] [item:: 1234]
- 45m What was done [for:: [[Project or area]]] [about:: [[Note]]]
```

- A range when start and end are known, otherwise a duration (`45m`, `1h`, `1h30m`, `1.5h`). Work past midnight: two lines, each on its own day.
- Exactly one target, the most specific one that fits. Two targets in one stretch: ask how to divide it.
- `item` only when the user named a work item.
- With the ledger module, each new line ends with `[ledger:: NUMBER]`: the account of its project or area, or the one the user names. None known: leave it out and name `/asb-ledger:assign` in one line. Never pick one yourself. On a correction of an existing line, leave its account as it is unless the user asks. With `modules.ledger` false, never write it.
- `about` only for a meeting or for a note the user named: one link. For a meeting use the `link` of the script as it is, `[about:: [[#10 30 Title|meeting]]]`.
- A meeting: `start` and `end` from the script, its `title` as description. A given `end` is used as it is, unless the user names another; the heading stays as it is. **`end` is empty: ask for the end or the duration.** The start of the next meeting may be an option, never an assumption. No `start`: ask for that too.
- Keep the user's words, short. **Never guess** a time, a duration or a target; ask.
- Names that occur twice: use the path, `[[folder/Name|Name]]`.

Check the lines together with what is already booked that day:

```sh
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py check --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR} <<'LINES'
- 09:00-10:30 …
LINES
```

Repair what `unreadable`, `unknown_targets`, `broken_links` and `unknown_accounts` name. For a correction, `check` still counts the old line; an overlap with that line is expected.

## Step 3: pause

Show all lines, the day total, and overlaps. Name gaps in one line, as information. One question round: consent, plus the times or targets that are still open. Ask for the consent in words, also when something else is open, and as a question of its own: a yes must mean one thing, so never join it to 'is there anything to add?' in one sentence. Show the lines and the day total even when only the target is missing, with `?` in its place. The user may skip a meeting: leave it out and write the rest.

## Step 4: write

1. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py new --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}` creates the daily note when it is missing and prints its path.
2. `Edit` the note: add the lines under `## Time`, ranges in order of time, durations after them. Heading missing: add it at the end of the note. A correction changes the existing line; do not add a second one.
3. **Way back.** For each booked meeting, add `[[#Time|booked]]` once: at the end of the line under its heading that starts with `Attendees:`, after ` · `, or as a line of its own right under the heading. Already there: leave it. Change nothing else in the meeting.
4. Set `updated`, then run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py report --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}` to confirm that the lines are counted.
5. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py draw --refresh --date YYYY-MM-DD --vault ${CLAUDE_PROJECT_DIR}`. It draws the picture of that day again, only when there is one. Run it once more with `--week` for the picture of that week. `existed` false: do not mention that picture.

Wrap up: the lines written and the day total. Next step: `/asb-time:report`.
