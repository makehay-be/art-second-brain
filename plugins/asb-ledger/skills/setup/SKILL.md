---
name: setup
description: "Adds the ledger module to an ART second brain vault: enables it in Kit-Config and creates the Ledger note with the tree of numbered accounts. Idempotent, never overwrites. Use when the user says 'add the ledger', 'set up accounts', 'I have to report per cost account', or runs /asb-ledger:setup."
argument-hint: ""
---

# Setup: ledger

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

**Nothing is written before the consent in step 2.**

1. **Plan** (writes nothing; `--module ledger` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module ledger --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
2. **Pause.** Show the plan as a list of files with their action, plus the edit of step 4. Show it in the message before the question, not only a summary. In the same round ask for consent and for the accounts: number, name, parent, and optionally the smallest and largest share. The user may add them later. **Never invent an account, a number or a share.** Accounts given: show them as the table that will be written.
3. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module ledger --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on);
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
   - accounts given: `Edit` the table under `## Accounts` in `<meta>/Ledger.md`, then run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ledger.py overview --vault ${CLAUDE_PROJECT_DIR}` and solve what `problems` names.
4. **Update `Conventions.md`** with `Edit`, only where it is missing: add as the last row of the table in §1, leaving the text around the table as it is: `| \`ledger\` | optional, on projects and areas | an account number | accounts; see [[Ledger]] |`.

Wrap up. Next step: `/asb-ledger:assign`.
