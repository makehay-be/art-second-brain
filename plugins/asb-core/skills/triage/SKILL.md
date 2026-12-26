---
name: triage
description: "Empties the vault inbox: proposes for every inbox note where it belongs (area, project, resource, archive, or delete), based on responsibility rather than topic, fixes its frontmatter (type, status, role, up), and moves it after one round of consent. Uses the Obsidian CLI when configured so backlinks follow; otherwise warns about links. Use when the user says 'triage my inbox', 'clean up the inbox', 'where does this note belong', 'organise my captures', or runs /asb-core:triage."
argument-hint: "[note name, default: the whole inbox]"
---

# Triage: from inbox to home

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Read `Conventions.md` §1, §2 and §5 in the meta folder.

## Step 1: read

- The inbox notes (all, or the one named), skipping the inbox hub note and the `capture/` folder unless asked.
- The area tree: list the folders under the areas folder with their hub notes, so you know which responsibilities exist.
- The active projects: hub notes of type project with status active.

## Step 2: decide per note

Apply the flow decision tree (Conventions §5), **by responsibility**:

| Question | If yes |
|---|---|
| Does it serve a time-bound outcome that has (or should get) a project? | that project folder |
| Does it serve an ongoing responsibility of one of my roles? | that area branch, as deep as the responsibility goes |
| Is it reference material I will look things up in, whoever uses it? | resources, in the matching subfolder |
| Is it done, outdated, or noise? | archive, or propose deletion |

Then the frontmatter: the final `type` and `status`, `role` for knowledge notes, `up` to the hub of the destination, remove the `inbox` tag and add `type/<type>`.

If a note needs a project that does not exist, propose the project (name `PRJ-<kebab-name>`, hub from `_tmpl-project`) instead of forcing it into an area.

## Step 3: pause

One table: note → destination → type/status/role → reason in a few words. Ask for consent in one round; the user may correct individual rows by number.

## Step 4: move

- Frontmatter first (`Edit`), then the move.
- With the CLI (`obsidian.cli` is true and `obsidian` exists): `obsidian move file=<name> to=<folder>`. Check the syntax with a bare `obsidian help move`; never pass flags.
- Without the CLI: create the note at the destination with `Write`, remove the original only after the user confirms, and list the notes that linked to it.

Wrap up: how many notes moved where, and what is left in the inbox.
