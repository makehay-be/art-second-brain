# Add the time module

## Why

Most organisations ask for a timesheet, and Product Owners and System Architects divide their time over many responsibilities. Reconstructing a week afterwards takes effort and is inaccurate. The daily note is already open during the day, so that is where a booking takes the least effort. Bookings on the same projects and areas as the notes also show whether time goes where it was planned.

## What Changes

- New optional plugin `asb-time`, which needs the journal module. Three skills:
  - `setup` adds the module and a note with the planned share of time per project or area;
  - `book` adds, corrects or completes bookings in a daily note, after consent;
  - `report` shows the total of a day, planned versus actual for a week or another period, and an export block to copy into a timesheet tool.
- A booking is one line in the daily note, with a time range or a duration, a project or area, and an optional work item:

  ```markdown
  ## Time

  - 09:00-10:30 Refinement [for:: [[Team-events]]] [item:: 1234]
  - 45m Review of the naming proposal [for:: [[PRJ-event-bus-rollout]]]
  ```

- `report` checks the bookings and names overlaps, gaps, unknown targets and lines it cannot read. It corrects nothing by itself.

### Out of scope

- A day timeline and a treemap. They follow in a second change.
- Accounts and account codes. They arrive with the `ledger` module.
- Reading from or writing to a timesheet tool (levels 2 and 3).
- A running timer, rounding, and bookings proposed from meeting headings or a calendar.

## Capabilities

### New Capabilities

- `time`: booking time in the daily note and reporting on it.

### Modified Capabilities

None.

## Impact

- New: `plugins/asb-time/`.
- Changed: the list of available modules in `shared/scripts/`, and with it a patch version of every plugin; the conventions note of `asb-core`.
- Existing vaults: no change until the module is set up. The daily note template does not change.
