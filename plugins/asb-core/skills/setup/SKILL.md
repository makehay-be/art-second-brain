---
name: setup
description: "Sets up the minimal ART second brain in an Obsidian vault: PARA folders (inbox, projects, areas, resources, archive, maps of content, meta) with hub notes, a Home note, Conventions, note templates, and Kit-Config.md, the configuration every other module of the suite reads. Asks which role(s) you hold (System Architect, Product Owner, or both), the folder names, and which Obsidian plugins you already use; needs none. Idempotent: never overwrites an existing file and shows the plan before writing. Use when the user says 'set up my vault', 'install the second brain', 'initialise the ART second brain', 'scaffold my vault', or runs /asb-core:setup. Run again later to see what is missing."
argument-hint: "[empty folder or existing vault, default: the session folder]"
---

# Setup: the minimal vault

Vault root: `${CLAUDE_PROJECT_DIR}` unless the user names another folder.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.
Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts/`. Assets: `${CLAUDE_PLUGIN_ROOT}/assets/vault/`.

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` first. This skill is the one exception to its Stage 0: the configuration may not exist yet, because this skill creates it.

## Step 1: what is already there

1. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py show --vault <vault>`.
   - Exit 0: a configuration exists. Skip to step 3; do not ask the questions again.
   - Exit 2 with "not found": continue with step 2.
   - Exit 2 with "invalid": stop and show the error. The user fixes `Kit-Config.md` first.
2. Look at the folder: is it empty, an existing Obsidian vault (`.obsidian/` present), or something else? An existing vault with its own structure is fine: nothing is overwritten, but tell the user which of their folders will sit next to the new ones.

## Step 2: four questions (one round)

Ask in **one** question round:

1. **Role(s)**: System Architect, Product Owner, or both. (Recommended: the role(s) you actually hold. "Both" adds a shared area for the tensions between the roles.)
2. **Folder names**: keep the defaults `00_Inbox, 10_Projects, 20_Areas, 30_Resources, 40_Archive, 50_MOC, 90_Meta` (recommended), or give your own.
3. **Obsidian plugins already in use** (multi-select): Dataview, Templater, Obsidian CLI. None is required. Dataview only adds live lists to hub notes.
4. **Existing field names**: use the kit names (`type`, `status`, `role`, …; recommended for a new vault), or map them to the names this vault already uses. If the user maps, ask for the mapping after this round and put it under `fields` and `values` in the configuration.

## Step 3: plan, pause, write

**Nothing is written before the consent in point 2, `Kit-Config.md` included.**

1. **Plan** (writes nothing):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault <vault> --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
   When step 1 found no configuration, add the answers of step 2: `--roles <architect,po> [--folders '<json>'] [--dataview] [--templater] [--cli]`.
2. **Pause.** Show the plan grouped by action: `create`, `create-folder`, `keep` (identical), `keep-differs` (exists with other content, left alone). Ask for consent.
3. **Write the configuration** (only creates it when absent), with the same answers:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py init --vault <vault> --roles <architect,po> [--folders '<json>'] [--dataview] [--templater] [--cli]`
   If the user gave a field or value mapping, edit the `fields`/`values` of the new `Kit-Config.md` now, then run `kit_contract.py check --vault <vault>` to validate.
4. **Apply**:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault <vault> --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`

## Step 4: point to the next steps

- For each chosen role: the role plugin's setup skill, `/asb-role-architect:setup` or `/asb-role-po:setup`. If that plugin is not installed, give the install command: `claude plugin install asb-role-architect@art-second-brain` (or `asb-role-po`); in Copilot CLI, `copilot plugin install` with the same name.
- Obsidian: open the folder as a vault, then Settings → Templates → set the template folder to `<meta>/Templates`.
- Folder Notes: **always** name this community plugin in the wrap-up as optional, also on a re-run with nothing to create. The hub notes already carry their folder's name, so with it a click on a folder opens its note. Never install it; when `.obsidian/community-plugins.json` lists `folder-notes`, say it is already there.
- Journal (daily and weekly notes), optional: `/asb-journal:setup`. If that plugin is not installed: `claude plugin install asb-journal@art-second-brain` (Copilot CLI: `copilot plugin install`, same name).
- Other optional modules (meetings, ledger, time tracking, connectors, always-on server) are announced in the README of the marketplace. They stay off until you enable them; the minimal vault never needs them.

Wrap up as in the workflow reference.
