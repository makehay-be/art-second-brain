# Design: pi-cadence module

## Context

PI and iteration dates differ per train, and holidays make them irregular. Two other plugins need the same calendar, and plugins cannot call each other's scripts.

## Goals / Non-Goals

**Goals:** one place for the dates, readable and editable in Obsidian, and the same answer in every skill.

**Non-Goals:** planning, capacity and anything from a tool outside the vault.

## Decisions

- **The iteration table in the hub note is the only source of the dates.** No start and end fields in frontmatter, because two copies drift apart. Rejected: dates in `Kit-Config.md`, because it grows with every PI and is awkward to edit.
- **A PI hub is recognised by its shape:** a note named like its folder, under the areas or archive folder, with an `## Iterations` table that holds dates. No new `type` value, so the PI note that `pi-objectives` writes can become the hub without changing it.
- **One folder per PI name.** A folder with that name that already exists under the areas folder is used; a new one goes under `<areas>/PI/`.
- **The calendar code is a shared script** (`shared/scripts/pi_calendar.py`), copied into every plugin by `build.py`.
- **Days left are calendar days and weekdays.** Public holidays are not known to the vault.

## Risks / Trade-offs

- [A table edited by hand has an error] → `status` names the line; that PI is left out until it is fixed.
- [Two PIs overlap] → `status` names both and uses the one that starts last.
