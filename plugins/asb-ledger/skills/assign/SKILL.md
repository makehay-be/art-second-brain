---
name: assign
description: "Gives a project or area its account in the ledger, after consent: writes the field ledger on that note, which the folders below inherit. Use when the user says 'link this project to account 1200', 'which account should this area get', 'assign the accounts', or runs /asb-ledger:assign."
argument-hint: "[project or area] [account number]"
---

# Assign accounts

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module ledger --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

## Step 1: collect

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ledger.py overview --vault ${CLAUDE_PROJECT_DIR}` gives the tree and the projects and areas without an account (`unlinked`). Nothing asked for: go through `unlinked`. No accounts yet: point to the table in the Ledger note and stop.

**Never guess** an account. You may suggest one when the name of the account clearly fits, marked as a suggestion.

## Step 2: check and pause

For each pair run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ledger.py assign --note NAME --account NUMBER --vault ${CLAUDE_PROJECT_DIR}` (writes nothing). Show one table: note, account and name, the account before (`before`, or `inherited` from above). With `modules.time` true and an account that changes, say: booking lines that carry their own account stay as they are; lines without one follow the new account. Ask for consent once, for all pairs.

## Step 3: write

The same command with `--write`, per pair.

Wrap up: what was written, and how many projects and areas are still without an account. Next step: `/asb-ledger:overview`.
