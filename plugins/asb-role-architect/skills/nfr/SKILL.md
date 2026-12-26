---
name: nfr
description: "Adds or reviews a non-functional requirement (NFR) in the vault's NFR catalogue: classifies it by ISO 25010 category, rewrites it as a measurable statement with metric, target and verification, scopes it to the systems or flows it constrains, and checks the catalogue for duplicates or conflicts. Mode 'review' checks the whole catalogue for unmeasurable or unverified NFRs. Use when the user says 'add an NFR', 'make this requirement measurable', 'which NFRs do we have for performance', 'review the NFR catalogue', or runs /asb-role-architect:nfr."
argument-hint: "<requirement text> | review"
---

# NFR: measurable non-functional requirements

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --role architect --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

## Mode: add (default)

1. **Classify** the requirement into one ISO 25010 category: performance efficiency, reliability, security, maintainability, compatibility, usability, portability, functional suitability.
2. **Make it measurable.** "The system shall …" with a metric, a target and a measurement method. "Fast" or "secure" is not a requirement; ask the user for the number, or for who can give it. Never invent a target.
3. **Scope**: which systems, flows or features it constrains. An NFR without scope constrains everything; say so if that is intended.
4. **Duplicates and conflicts.** Read the catalogue (`<resources>/NFR-catalogue/`). Same category and overlapping scope: propose to merge or to sharpen. Contradicting targets: flag it as a conflict.
5. **Pause.** Show the note: name `NFR-<category>-<kebab-name>`, frontmatter, statement, measure table, and any duplicate or conflict.
6. **Write** from `<meta>/Templates/_tmpl-nfr.md`.

## Mode: review

Read every NFR note and report in one table: name, category, measurable (yes/no), target set (yes/no), verification defined (yes/no), last updated. No pause, no writes; offer to fix the worst three with mode add.

Wrap up: what was added or found, and which numbers someone still has to deliver.
