---
name: setup
description: "Adds the meetings module to an ART second brain vault: enables it in Kit-Config, creates the Meetings folder with its hub note and the meeting note template, and sets how meeting notes come in (paste, file, or your own meeting-notes connector, read-only). Idempotent, never overwrites. Use when the user says 'add the meetings module', 'set up meeting notes', 'I want to process my meetings', 'connect my meeting notes tool', or runs /asb-meetings:setup."
argument-hint: ""
---

# Setup: meetings

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

0. **Look for a connector.** Search the session's tools for those of a meeting-notes tool: ones that list or search meetings and read their notes or transcript (such as `search_meetings`, `list_meetings`, `get_meeting_transcript`). A calendar or mail tool does not count. Do not call one yet.
1. **Plan** (writes nothing; `--module meetings` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module meetings --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
2. **Pause.** Show the plan as a list of files with their action, plus the small edits to `Conventions.md` (point 5). Show it in the message before the question, not only a summary. In the same round ask for consent and for the level of `meetings`:
   - **1, file-drop** (recommended without connector): transcripts and minutes dropped in `<inbox>/capture/`; pasting still works;
   - **2, connector, read-only** (recommended with connector): reads the meeting you pick from your note tool; pasting and files still work. Offer it only when step 0 found such tools, and name them;
   - **0, manual**: paste only.
   A level already set above 0: keep it and do not ask, unless the user asks to change it, or it is 1 and step 0 found a connector: then offer 2 once. No tools and the user wants level 2: tell them to add the connector of their note tool in Claude and run this setup again.
3. **Test one read** at level 2: list or search the meetings of the last 7 days and report only how many were found. When it fails, say what failed and set level 1.
4. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module meetings --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on; it also adds the `meeting` type value);
   - set `levels.meetings` in `Kit-Config.md` to the chosen level, and run `kit_contract.py check` to validate;
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
5. **Update `Conventions.md`** with `Edit`, using the configured names, and only where the content is missing: §1 covers `date` for meeting notes (`YYYY-MM-DD`, the day of the meeting), with one row per field: a row that lists `date` but says nothing about meeting notes does not cover it, so extend that row to name meeting notes too; add a row only when no row lists `date`; §2 type list gets the `meeting` value; §4 gets the naming row for the meeting note (`Meeting-YYYY-MM-DD-<kebab-name>`).
6. **Tell the user** that at level 2 the skills only read from the note tool, and that what they read becomes part of the Claude session. Then where a meeting lands: with the journal module on, under its own heading in the daily note, and in the Meetings folder only on request; with it off, always as one note in the Meetings folder.

Wrap up; after a test read, the report says how many meetings it found. Next step: `/asb-meetings:process`.
