# Add the calendar connector

## Why

The meetings of a day are in the calendar, and the user types them over into the daily note.

## What Changes

- New optional plugin `asb-connector-calendar` with three skills: `setup`, `day` and `focus`.
- Input: an `.ics` file in the inbox capture folder, a calendar connector or MCP server that the
  user set up in Claude, or a paste. The plugin ships no server.
- `day` shows the meetings and free slots of one day and, with the journal on, puts the meetings as
  headings in the daily note after consent.
- `focus` creates a block in the user's own calendar, at level 3 only, after consent for that block.
- A shared rule for writes to external systems, with one audit line per write. A hook makes Claude
  Code ask before a tool of a calendar server that can change something.
- `asb-meetings` writes under a heading the calendar put there.

### Out of scope

- Invitations, attendees, and changing or deleting events.
- Pushed input (level 4) and a picture of the calendar.
- Events of more than one day in one run.

## Capabilities

### New Capabilities

- `calendar`: the meetings and free slots of a day, and focus blocks.

### Modified Capabilities

None.

## Impact

- New: `plugins/asb-connector-calendar/`, `shared/references/writes.md`, `shared/scripts/write_log.py`.
- Changed: the `process` skill of `asb-meetings`; a patch version of every plugin for the shared files.
- Existing vaults: nothing changes until the module is set up.
