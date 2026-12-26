---
name: setup
description: "Adds the calendar connector to an ART second brain vault: enables it in Kit-Config, sets how the calendar comes in (file, connector, or connector with focus blocks) and creates the settings note with the working day. Idempotent, never overwrites. Use when the user says 'connect my calendar', 'add the calendar module', or runs /asb-connector-calendar:setup."
argument-hint: ""
---

# Setup: calendar

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

1. **Look at the session**: is there a calendar tool (a calendar connector or MCP server)? Which tools does it have, and can one create an event? Do not call a tool that changes anything.
2. **Plan** (writes nothing):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module connector-calendar --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
3. **Pause.** Show the plan, and in the same round ask for consent and for the level of `calendar`, offering only what the session can do and marking one as recommended:
   - **2, read the calendar** (recommended with a calendar tool);
   - **3, read and create focus blocks**, only when a tool can create an event. Every block is still shown and agreed first;
   - **1, file** (recommended without a calendar tool): an `.ics` export dropped in `<inbox>/capture/`;
   - **0, manual**: paste the meetings.
   Ask for the working day too when the user wants something else than 09:00-17:00.
4. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module connector-calendar --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on);
   - set `levels.calendar` in `Kit-Config.md`, and run `kit_contract.py check` to validate;
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
   - a working day other than the default: `Edit` the table in `Calendar-settings.md`.
5. **Test a read** at level 2 or 3: ask the calendar tool for today's events and say how many there are.
6. With a calendar tool whose server name does not contain "calendar", say that Claude Code is not made to ask before a write by that tool; only the rule of the skill protects.

Wrap up. Next step: `/asb-connector-calendar:day`. At level 1, `agenda.py files` tells whether an `.ics` file is already there; ask for one only when it is not.
