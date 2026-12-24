# Design: time module

## Context

The daily note belongs to the user and may hold any text. Totals must be exact, so a script calculates them; the skill turns words into bookings. The module works without Obsidian community plugins.

## Goals / Non-Goals

**Goals:** a booking the user can also type by hand, and totals that are the same every time.

**Non-Goals:** billing, approval of hours, and a judgement on how the user spends time.

## Decisions

- **A booking is a plain list line with inline fields.** It is readable, can be typed without a skill, and Dataview users can query it. Rejected: a table, because it is awkward to type, and frontmatter, because it hides the bookings.
- **The target is a link to a project or area note.** Renames in Obsidian update it, and there is no second list of codes. The `ledger` module can later map these notes to accounts. Rejected: free text, because a typing error creates a new category.
- **Planned time is a percentage of the time worked.** It stays correct in a short week, with part-time work and with leave. Rejected: hours per week, because every absence then shows as a shortfall.
- **The plan lives in its own note, `Time-plan`, in the meta folder.** It holds one table with a target and a percentage, so the user can change it without touching the configuration.
- **A target includes what lies below it.** Time booked on a note in a subfolder counts for the nearest planned folder above it.
- **`## Time` is added on first use.** The daily template belongs to the user.
- **The export has fixed columns:** date, start, end, hours, target, item, description, separated by semicolons. A timesheet tool with another layout is a matter for a later connector.

## Risks / Trade-offs

- [A booking typed by hand has an error] → `report` lists the line and leaves it out of the totals, visibly.
- [Descriptions contain confidential text that ends up in a timesheet tool] → the export is only shown; the user copies it.
- [Leave distorts the plan] → a line for leave in `Time-plan` can be marked as not worked, and is then left out of the percentages.
