---
name: setup
description: "Adds the time module to an ART second brain vault: enables it in Kit-Config, creates the time plan note with the planned share per project or area, and a Leave note. Needs the journal module. Idempotent, never overwrites. Use when the user says 'add time tracking', 'set up my timesheet', 'I want to book my time', or runs /asb-time:setup."
argument-hint: ""
---

# Setup: time

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": tell the user to run `/asb-core:setup` first and stop. Exit 2 because `journal` is not enabled: time is booked in the daily note, so tell the user to run `/asb-journal:setup` first and stop.

## Steps

1. **Plan** (writes nothing; `--module time` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module time --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
2. **Pause.** Show the plan as a list of files with their action, plus the small edits to `Conventions.md` and to an older `Time-plan.md` (points 5 and 6). Show it in the message before the question, not only a summary. List the role branches under the areas folder and the active projects, and ask in the same round:
   - consent;
   - the planned share of each, as a percentage of the time worked, together 100%. Skipping is fine: the report then shows only actual time. Never propose percentages of your own.
   `Time-plan.md` already exists with shares: do not ask for them again.
3. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module time --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on);
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
4. **Shares given?** `Edit` the table in `Time-plan.md` in the meta folder: one row per project or area, `| [[Name]] | 60% |`. Keep the row for leave. Then run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py report --vault ${CLAUDE_PROJECT_DIR}` and solve what `problems.plan` names.
5. **Update `Conventions.md`** with `Edit`, only where it is missing: §1 gets a row for `for` / `item` / `about` (inline fields on booking lines in the daily note: a link to a project or area / a work item / a link to a meeting heading or note) that points to `[[Time-plan]]`. A row without `about`: add it there.
6. **`Time-plan.md` from before version 0.2.0** does not explain `about`. Offer in the same round to add one line under its booking section: `about` is an optional link to the note you worked on, or to a heading in the daily note, with the colon left out (`10:30` becomes `10 30`).

Wrap up. Next step: `/asb-time:book`.
