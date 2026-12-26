---
name: post
description: "Creates one new work item in Azure DevOps, or adds one comment to an existing one, after showing the exact text and getting your yes. Never changes or deletes anything that exists. Use when the user says 'create a story for this', 'add this to the backlog', 'comment on item 123', 'put this decision on the work item', or runs /asb-connector-ado:post."
argument-hint: "[new <type>|comment <item id>] [note or text]"
---

# Post to the backlog

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/writes.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module connector-ado --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message; `/asb-connector-ado:setup` adds the module.
Project, team and area path: `<meta>/Backlog-connection.md`.

## What it does, and nothing else

- **A new work item:** type, title, description, acceptance criteria, and the area and iteration path.
- **A comment** on one existing item.

Changing the state, assignee, fields or links of anything that exists, adding a child under an item, and deleting: say that this skill does not do that and that the user does it on the board. A new item gets no assignee and no state.

## Step 1: draft

Take the text from the user or the note they name; add no facts, and leave out sensitive remarks about people. Ask for the item type when it is not clear; with a connector, use a type the project has. For a comment, read the item first and show its title, so that the user can see it is the right one. For a new item, search for an open item with about the same title and name it.

## Step 2: preview, then pause

Show, in the message itself: the project, the action, the item (id and title) or the new item's type, and the exact text of every field. Ask for a yes for this one write. A change to the text means a new preview.

**Level below 3, or no write tool in the session:** give the same text to copy into the backlog tool, say in one line why, and write nothing anywhere.

## Step 3: write once

After the yes: `wit_work_item_write` with `create`, or `wit_work_item_comment_write` with `add` (or the server's tool that does the same). Claude Code asks once more before the tool runs. When the call fails or the answer is unclear, do not repeat it: read back (search by title, or list the comments) and report what you find.

## Step 4: log

After a write that succeeded:
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/write_log.py --system azure-devops --action "<created <type> | commented on> <id> \"<title>\" in <project>" --vault ${CLAUDE_PROJECT_DIR}`
Pass the title with quotes and `$` removed, so the shell cannot read it as a command.

Wrap up: the id, the link when the server gives one, and that the log has the line.
