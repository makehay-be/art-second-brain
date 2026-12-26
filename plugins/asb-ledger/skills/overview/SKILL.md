---
name: overview
description: "Shows the account tree of the ledger, the projects and areas per account, and those without one. Reads only. Use when the user says 'show my accounts', 'which account is this project on', 'what is not linked to an account yet', or runs /asb-ledger:overview."
argument-hint: "[account number]"
---

# Ledger overview

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module ledger --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

This skill only reads: no pause, and it changes no note.

## Steps

1. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ledger.py overview --vault ${CLAUDE_PROJECT_DIR}`
2. Show the tree, indented by `depth`, with the guardrails and the linked projects and areas by name. Then `unlinked`, `unknown` (a number that is not in the tree) and `problems`, only when there are any.

With `modules.time` true, point to `/asb-time:report` for the time per account. Next step when something is unlinked: `/asb-ledger:assign`.
