---
name: pi-objectives
description: "Drafts, sharpens or closes the team's PI objectives as notes: one note per objective, phrased as a business outcome rather than a feature list, with planned business value, the features that deliver it, dependencies and risks, committed or uncommitted; at the end of the PI records the actual value and the predictability percentage. Works from pasted planning output or a conversation, no connector needed. Use when the user says 'write our PI objectives', 'are these objectives SMART', 'turn these features into objectives', 'close the PI objectives', 'what was our predictability', or runs /asb-role-po:pi-objectives."
argument-hint: "<draft|review|close> [PI name]"
---

# PI objectives

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --role po --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

Where objectives live: `<areas>/Product-Owner/ART-coordination/<PI name>/`, one note per objective, named `PIO-<PI name>-<nr>-<kebab-name>`. With `modules.pi-cadence` true, the folder of a PI is what this prints, existing or not: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pi_calendar.py folder --name <PI name> --vault ${CLAUDE_PROJECT_DIR}`. Use it for the objectives and the summary note, and take the PI name from the calendar (`pi_calendar.py status`, key `known`) when the user says "this PI". On a `ContractError`, stop and show it. When that folder holds the PI note (`<PI name>.md`), the objectives get `up` to `[[<PI name>]]` instead of `[[ART-coordination]]`.

## Mode: draft (default)

1. **Input**: pasted planning output, the features in scope, or the conversation. Ask for the PI name.
2. **Phrase each objective as an outcome**: what is true for the business at the end of the PI. A list of features is not an objective; group features under the outcome they serve.
3. **Check** each objective: specific, measurable, achievable within the PI, relevant to a business owner, time-bound by the PI. Mark it **committed** or **uncommitted** (uncommitted = planned but with too much uncertainty to promise).
4. **Business value** (1–10) is assigned by business owners in planning: leave it empty when it was not assigned. Never invent it.
5. **Pause**: show all objectives in one table (nr, objective, committed, features, value). Ask for consent.
6. **Write** one note per objective from `<meta>/Templates/_tmpl-pi-objective.md`.

## Mode: review

Read the objective notes of the PI and report per objective what weakens it (feature-shaped, unmeasurable, no business value, dependency without owner). No writes.

## Mode: close

1. Ask for the **actual value** per objective, as agreed with the business owners.
2. Prepare "Result at the end of the PI" for each note and status `done`; nothing is written before the consent of step 4.
3. Compute **predictability** = sum of the actual value of **all** objectives ÷ sum of the planned value of the **committed** objectives: uncommitted objectives add to the actual value and never to the planned value. Show the calculation in these words.
4. **Pause.** Show the values per objective, the calculation and the two files to write. Ask for consent.
5. **Write** the objective notes, then keep the result in the PI summary note `<areas>/Product-Owner/ART-coordination/<PI name>/<PI name>.md` (configured field and value names: type `moc`, status `done`, role `po`, `up` to `[[ART-coordination]]`):
   - `## Objectives`: a table with objective (link), committed, planned value, actual value;
   - `## Predictability`: the calculation and the percentage.
   The note exists already (from an earlier close, or the hub of the PI calendar): `Edit` it, replace those two parts or add the ones that are missing, with their headings, above `## Iterations` (a table of objectives from an earlier close without a heading gets the heading), set status `done` and `updated`, and leave the rest, the `## Iterations` table included.

Wrap up: the objectives written or closed, and the predictability when closing.
