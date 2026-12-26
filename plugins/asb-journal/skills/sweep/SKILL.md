---
name: sweep
description: "Empties the stock of open markers in the journal: for each candidate, waiting-for, decision, question, risk and fact it proposes to move it to a project, area or resource note, turn it into an open point with a code, promote it to an action, or drop it. Use when the user says 'sweep my journal', 'process the markers', 'what is still open', 'move these risks to the project', or runs /asb-journal:sweep."
argument-hint: "[a date, default today]"
---

# Sweep: from journal to home

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module journal --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.
Read `Journal-conventions.md` in the meta folder: the vault's copy defines the markers.
The letters are the `markers` object in the JSON; below, a marker is named (`action`, `fact`, …) and you write it as `#` plus its configured letters.

## Step 1: collect

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/journal.py collect --vault ${CLAUDE_PROJECT_DIR} [--date YYYY-MM-DD]`

Actions (`action`) stay where they are; mention only the overdue ones. Read the hub notes under the projects, areas and resources folders to know the destinations.

## Step 2: propose per marker

| Marker | Usual outcome |
|---|---|
| `candidate` | promote to `action` (needs a date or moment), an open point, or drop |
| `waiting` | keep while still waiting; drop when delivered; ask for a follow-up action when it is old |
| `decision` | the project's `## Log`, dated; an architecture decision: suggest `/asb-role-architect:adr` when that role is on |
| `question`, `risk` | an open point in the project or area that owns it, or drop when answered |
| `fact` | by `subtype`, as in the table of `Journal-conventions.md` (the vault's copy wins); group these rows by destination |

## Step 3: pause

One numbered table: line → proposal → destination. One round of consent; the user corrects rows by number. No destination that fits: leave the line open and say so. A bare `fact` or an unknown subtype: propose one in the table and write it into the journal line with the rest. Absence, capacity and sensitive personal matters: propose to drop. Never create a project for one line.

## Step 4: apply

- **Open point:** get the code with `journal.py next-op <CONTEXT> --vault ${CLAUDE_PROJECT_DIR}`, one call right before each write. Add under `## Open points` of the destination:
  `- [ ] **OP-<CONTEXT>-<NR>** — text ^op-context-nr`
- **Moved:** add the dated line to the destination, then append `✖ YYYY-MM-DD → [[note]]` to the journal line (link to the block for an open point).
- **Dropped:** append `✖ YYYY-MM-DD reason`.
- **Promoted:** edit the journal line itself into `- [ ] #<action> … [owner:: me] 📅 YYYY-MM-DD`.
- Set `updated` on every note you changed.

Wrap up: counts per outcome and what stays open.
