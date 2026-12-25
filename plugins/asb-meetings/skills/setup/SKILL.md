---
name: setup
description: "Adds the meetings module to an ART second brain vault: enables it in Kit-Config, creates the Meetings folder with its hub note and the meeting note template, and sets how meeting notes come in (paste or file). Idempotent, never overwrites. Use when the user says 'add the meetings module', 'set up meeting notes', 'I want to process my meetings', or runs /asb-meetings:setup."
argument-hint: ""
---

# Setup: meetings

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and the session folder for the second, here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

1. **Plan** (writes nothing; `--module meetings` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module meetings --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
2. **Pause.** Show the plan as a list of files with their action, plus the small edits to `Conventions.md` (point 4). Show it in the message before the question, not only a summary. In the same round ask for consent and for the level of `meetings`:
   - **1, file-drop** (recommended): transcripts and minutes dropped in `<inbox>/capture/`; pasting still works;
   - **0, manual**: paste only.
   A level already set above 0: keep it and do not ask.
3. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module meetings --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on; it also adds the `meeting` type value);
   - set `levels.meetings` in `Kit-Config.md` to the chosen level, and run `kit_contract.py check` to validate;
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
4. **Update `Conventions.md`** with `Edit`, using the configured names, and only where the content is missing: §1 covers `date` for meeting notes (`YYYY-MM-DD`, the day of the meeting), with one row per field: a row that lists `date` but says nothing about meeting notes does not cover it, so extend that row to name meeting notes too; add a row only when no row lists `date`; §2 type list gets the `meeting` value; §4 gets the naming row for the meeting note (`Meeting-YYYY-MM-DD-<kebab-name>`).
5. **Tell the user** where a meeting lands: with the journal module on, under its own heading in the daily note, and in the Meetings folder only on request; with it off, always as one note in the Meetings folder.

Wrap up. Next step: `/asb-meetings:process`.
