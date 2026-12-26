---
name: new-note
description: "Creates a new note of a given type (project, area, permanent, reference, idea, consideration, procedure, person, map of content) directly in its home folder, from the vault's own template, with frontmatter that follows Conventions and Kit-Config. For a project it creates the folder and hub note together. Use when the user says 'create a project for', 'new area note', 'make a permanent note about', 'start a consideration under', 'add a person note for', or runs /asb-core:new-note."
argument-hint: "<type> <title> [under <parent>]"
---

# New note: from template to home

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

## Steps

1. **Type and title** from the argument. Missing type: infer it from the request and say which one you chose. The type must be in the configured `type` values; a role type (`adr`, `pi-objective`, …) belongs to that role's plugin: point to its skill instead. `daily` and `weekly` belong to `/asb-journal:daily` and `/asb-journal:weekly`, and only when the journal module is on. With the meetings module on, type `meeting` and any note of a meeting, also an empty one, belong to `/asb-meetings:process`: point to it and write nothing.
2. **Template**: `<meta>/Templates/_tmpl-<type>.md` in the vault (the vault's copy wins; the user may have changed it). Replace `{{title}}` and `{{date:YYYY-MM-DD}}` yourself.
3. **Home folder** (Conventions §4 and §5):
   - project → `<projects>/PRJ-<kebab-name>/PRJ-<kebab-name>.md` (folder note);
   - consideration → inside the parent project folder, `up` to the project hub;
   - area → a new branch folder with a hub note of the same name, under the parent area;
   - person → `<resources>/People/`; create that folder with a hub note if it does not exist;
   - map of content → `<moc>/MOC-<name>.md`;
   - permanent, reference, procedure, idea → the area, project or resources folder the user names; ask if unclear.
4. **Fill in** what the user already said (outcome, owner, role, parent). Leave the rest as template prompts.
5. **Pause** only for a project or an area (they shape the structure): show path and frontmatter, then write. Other notes: write directly.
6. **Write**: with the CLI `obsidian create path=<path> content=<…>` (check `obsidian help create`), otherwise `Write`.

Wrap up: the path, and for a project the next useful step (fill the definition of done).
