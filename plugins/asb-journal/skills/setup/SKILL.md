---
name: setup
description: "Adds the journal module to an ART second brain vault: enables it in Kit-Config, creates the journal folder with its hub note, the daily and weekly templates and the journal conventions (seven markers and open-point codes). Idempotent, never overwrites. Use when the user says 'add the journal', 'set up daily notes', 'I want a daily note', or runs /asb-journal:setup."
argument-hint: ""
---

# Setup: journal

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

1. **Plan** (writes nothing; `--module journal` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module journal --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
2. **Pause.** Show the plan as a list of files with their action, plus the small edits to `Home.md` and `Conventions.md` (point 4). Show it in the message before the question, not only a summary. Ask for consent, and in the same round whether to keep the marker letters `A C W D Q R F` (recommended) or use the vault's own.
3. **Enable and apply**:
   - enable the module (no-op if already on; it also adds the `daily` and `weekly` type values):
     `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module journal --vault ${CLAUDE_PROJECT_DIR}`
   - other letters chosen: set them under `markers` in `Kit-Config.md` now, and run `kit_contract.py check` to validate;
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
4. **Update the two notes** that existed before this module, with `Edit`, using the configured names, and only where the content is missing:
   - `Home.md`, table "Where things go": `| [[<journal folder>]] | Daily and weekly notes. |`
   - `Conventions.md`: §2 type list gets `daily` and `weekly`; §1 gets a row for `date` / `week` (journal notes, `YYYY-MM-DD` / `YYYY-Www`) that points to `[[Journal-conventions]]` (one row per field: a row that lists `date` but says nothing about journal notes does not cover it, so extend that row to name journal notes too; add a row only when no row lists `date`); §4 gets the naming rows for the daily note (`YYYY-MM-DD`) and weekly note (`YYYY-Www`).
5. **Tell the user** that Obsidian's core Daily notes plugin can use the same template: folder `<journal>`, date format `YYYY/YYYY-MM/YYYY-MM-DD`, template `<meta>/Templates/_tmpl-daily`.

Wrap up. Next step: `/asb-journal:daily`.
