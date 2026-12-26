---
name: setup
description: "Adds the PI cadence module to an ART second brain vault: enables it in Kit-Config, creates the PI area with its hub note and the PI template. Idempotent, never overwrites. Use when the user says 'add the PI calendar', 'set up PIs and iterations', 'I want to track our program increments', or runs /asb-pi-cadence:setup."
argument-hint: ""
---

# Setup: PI cadence

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

**Nothing is written before the consent in step 2.**

1. **Plan** (writes nothing; `--module pi-cadence` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module pi-cadence --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
2. **Pause.** Show the plan as a list of files with their action, plus the two small edits of step 4. Show it in the message before the question, not only a summary. Ask for consent.
3. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module pi-cadence --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on);
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
4. **Two edits** with `Edit`, only where the content is missing:
   - the Areas hub (`<areas>/<areas>.md`): add `- [[PI]]: Program Increments and iterations.` to its `## Branches` list;
   - `Conventions.md` §4: a naming row `| PI note | exactly the folder name of the PI | \`PI-2027-1\` |`.

Wrap up. Next step: `/asb-pi-cadence:new-pi <name> <start date>`.
