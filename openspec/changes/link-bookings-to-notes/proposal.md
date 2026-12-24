# Link bookings to meetings and notes

## Why

In the trial run, bookings under `## Time` and meetings under `## Meetings` in the same daily note knew nothing of each other. The user types the start time and the subject of a meeting twice, and cannot get from a time slot to the notes that belong to it.

## What Changes

- **A booking can link to what it is about**, with an optional third field: a meeting heading in the same daily note, or any note the user worked on.

  ```markdown
  ## Time

  - 10:30-11:00 Event bus sync [for:: [[ART-coordination]]] [about:: [[#10 30 Event bus sync|meeting]]]
  - 13:00-14:30 Retry design [for:: [[PRJ-order-sync]]] [about:: [[Retry-queue-design]]]
  ```

- **`book` proposes the meetings of the day** that have no booking yet. The start time comes from the meeting heading. The user confirms the end or the duration, and the project or area.
- **The way back:** a booked meeting gets a link to the time section on the line under its heading.
- **`report` for a day** names the meetings that have no booking yet. It changes nothing.

Bookings without the new field stay valid, and nothing is added to them afterwards.

### Out of scope

- A day timeline and a treemap. They are the next change, `show-time-visually`. How to draw them without a community plugin has to be tried in Obsidian first, and this change does not need it.
- Notes placed inside a time slot, with the booking as their heading. That would change how the daily note is built up.
- Meetings from a calendar, and an end time derived from a transcript.
- The link in the export block: a timesheet tool cannot follow it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `time`: bookings can link to a meeting or note, and meetings without a booking are proposed and reported.

## Impact

- Changed: `bookings.py` and the skills `book` and `report` of `asb-time`; the booking section of the `Time-plan` template and the conventions note of `asb-core`.
- Not changed: `asb-meetings`, the journal skills and the configuration.
- Existing vaults: `Time-plan.md` was copied once and is not updated. The setup skill offers to add the new field to its explanation.
