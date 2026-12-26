---
name: setup
description: "Adds the System Architect role to an ART second brain vault: enables the role in Kit-Config, creates the Architect area branch (vision and solution intent, architectural runway, quality and NFRs, alignment and guidance), the ADR and NFR catalogue folders, a note that explains RCDA, and the ADR, NFR and enabler templates. When the Product Owner role is also on, adds the Shared area. Idempotent, never overwrites. Use when the user says 'add the architect role', 'set up the architect part', 'I am a system architect', or runs /asb-role-architect:setup."
argument-hint: ""
---

# Setup: System Architect role

Vault root: `${CLAUDE_PROJECT_DIR}`. Scripts: `${CLAUDE_PLUGIN_ROOT}/scripts/`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

**Nothing is written before the consent in step 3**: the role is not enabled yet either.

1. **Plan** (writes nothing; `--roles` previews the role):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --roles architect --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault --assets-if both-roles=${CLAUDE_PLUGIN_ROOT}/assets/vault-both-roles`
2. **Check the two shared notes** that the core setup wrote before this role existed:
   - the Areas hub (`<areas>/<areas>.md`): does its `## Branches` list contain `[[Architect]]`? If not, plan to add `- [[Architect]]: the System Architect role.` (and `- [[Shared]]: work that serves both roles.` when both roles are on).
   - `Conventions.md`: does §2 list the types `adr` and `nfr` (configured names), and does §1 have rows for `decided`/`supersedes` and `category`/`scope`? If not, plan to add them.
3. **Pause.** Show the plan (files to create, the change to `Kit-Config.md`, the two edits). Ask for consent.
4. **Apply**, in this order:
   - enable the role (no-op if already on): `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --role architect --vault ${CLAUDE_PROJECT_DIR}`
   - the scaffold command of step 1 with `apply` instead of `plan`, without `--roles`;
   - the two edits with `Edit`.

Wrap up. Next steps: `/asb-role-architect:adr` for a first decision record, or `/asb-role-architect:nfr`.
