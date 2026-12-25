# Add the day and week rhythm

## Why

The modules are building blocks, and the user has to know which skill to run when.

## What Changes

- New optional plugin `asb-rhythm` with four skills: `day-start`, `day-close`, `week-start` and
  `week-close`. Each runs the existing skills in a fixed order.
- A step appears only when its module is on, can be skipped, and writes only the way the skill it
  runs writes today. `week-start` only reads.
- The phrase "start my day" moves from the `daily` skill to `day-start`.

### Out of scope

- Running at set hours (belongs to `server`), own times or an own order of steps, role-specific
  steps, reading a whole week from the calendar, new notes or settings.

## Capabilities

### New Capabilities

- `rhythm`: day start, day close, week start and week close over the modules that are on.

### Modified Capabilities

None.

## Impact

- New: `plugins/asb-rhythm/`, depending on `asb-core` and `asb-journal`.
- Changed: the description of the `daily` skill.
- Existing vaults: nothing changes; the plugin needs no setup.
