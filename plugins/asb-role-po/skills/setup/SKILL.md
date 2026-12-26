---
name: setup
description: "Adds the Product Owner role to an ART second brain vault: enables the role in Kit-Config, creates the Product Owner area branch (backlog management, team events, ART coordination, stakeholders), the ART-working resource folder, and the PI objective and backlog snapshot templates. When the System Architect role is also on, adds the Shared area. Idempotent, never overwrites. Use when the user says 'add the product owner role', 'set up the PO part', 'I am a product owner', or runs /asb-role-po:setup."
argument-hint: ""
---

# Setup: Product Owner role

Vault root: `${CLAUDE_PROJECT_DIR}`. Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts/`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

**Nothing is written before the consent in step 3**: the role is not enabled yet either.

1. **Plan** (writes nothing; `--roles` previews the role):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --roles po --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault --assets-if both-roles=${CLAUDE_PLUGIN_ROOT}/assets/vault-both-roles`
2. **Check the two shared notes** that the core setup wrote before this role existed:
   - the Areas hub (`<areas>/<areas>.md`): does its `## Branches` list contain `[[Product-Owner]]`? If not, plan to add `- [[Product-Owner]]: the Product Owner role.` (and `- [[Shared]]: work that serves both roles.` when both roles are on).
   - `Conventions.md`: does §2 list the types `pi-objective` and `backlog` (configured names), and does §1 have rows for `pi`/`business_value`/`committed` and `snapshot`/`scope`? If not, plan to add them.
3. **Pause.** Show the plan (files to create, the change to `Kit-Config.md`, the two edits). Ask for consent.
4. **Apply**, in this order:
   - enable the role (no-op if already on): `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --role po --vault ${CLAUDE_PROJECT_DIR}`
   - the scaffold command of step 1 with `apply` instead of `plan`, without `--roles`;
   - the two edits with `Edit`.

Wrap up. Next steps: `/asb-role-po:backlog-note` with a pasted backlog, or `/asb-role-po:pi-objectives`.
