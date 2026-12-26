---
name: report
description: "Reports on booked time: the total of a day, planned versus actual share per project or area for a week, a PI, an iteration or another period, overlaps, gaps and unreadable lines, and an export block to copy into a timesheet tool. Reads only. Use when the user says 'how many hours today', 'where did my week go', 'planned versus actual', 'export my timesheet', 'check my bookings', or runs /asb-time:report."
argument-hint: "[day, week or period] [export]"
---

# Time report

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module time --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message.

This skill only reads: no pause, and it changes no note.

## Step 1: calculate

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/bookings.py report <period> --vault ${CLAUDE_PROJECT_DIR}`

| The user asks for | Period |
|---|---|
| nothing, or today | none |
| another day | `--date YYYY-MM-DD` |
| a week | `--week`, with `--date` for another week |
| any other period | `--from YYYY-MM-DD --to YYYY-MM-DD` |
| this PI, or a PI by name (only with `modules.pi-cadence` true) | `--pi` or `--pi NAME` |
| this iteration, or one of a PI (same) | `--iteration current`, or `--pi NAME --iteration 3` |

With `--pi` or `--iteration`, start the report with the PI, the iteration and the dates from the JSON. With `--date`, `current` means the PI of that day. With `modules.pi-cadence` false, do not mention PIs.

Use the numbers of the script; never add up yourself. Write minutes as hours and minutes (`7h30`).

## Step 2: show

- **Day**: the total, then the time per project or area.
- **Week or period**: the total and the time worked, then one table with planned, actual and difference per line of `plan`, then `unplanned` and `not_worked` apart. A plan without shares: show only the actual time and mention `Time-plan` once.
- **Problems**, only when there are any: lines that are not in the totals with their reason, overlaps (both lines are counted in full), unknown targets, links to a heading or note that does not exist (their time counts), gaps, and problems in the plan.
- **Accounts** (the keys `accounts` and `no_account`, only with the ledger module): a second table with account and name, indented by `depth`, time, share of the time worked, and the guardrail (`min`–`max`) with `above` or `below` named. Then the time without an account, with `/asb-ledger:assign` as the fix. Name `unknown_accounts` with the problems. Without the keys, do not mention accounts.
- **`meetings_not_booked`** (one day only, with the meetings module or the calendar connector on): name them and suggest `/asb-time:book`. The key is absent or empty: do not mention meetings.
- Give the facts. Do not judge how the user spends time unless they ask.

## Step 3: export, only on request

Same period, with `export` instead of `report`. Show the output unchanged in one code block, and how many lines were left out (standard error). Never write it to a file or send it anywhere unless the user asks.

Wrap up: the total, and the most important problem to solve, with `/asb-time:book` when a booking needs correcting.
