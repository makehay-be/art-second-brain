# Add the Azure DevOps connector

## Why

The role skills work from what the user pastes or drops as a file. The backlog, the iterations and the
team's capacity already live in the backlog tool, and a decision or an enabler often has to go back there.

## What Changes

- New optional plugin `asb-connector-ado` with three skills: `setup`, `fetch` and `post`.
- Read: backlog items, iterations and capacity, pasted (level 0), from a CSV export in the inbox
  capture folder (level 1) or through the connector the user set up in Claude (level 2).
- Write (level 3): create one new work item, or add one comment to an existing one. Always after a
  preview and a yes for that one write, with a line in the write log.
- The `backlog-note` skill reads the CSV export and the connector the same way.
- The plugin ships no server and asks for no token.

### Out of scope

- Changing or deleting anything that exists: state, assignment, fields, links, comments.
- Linking a new work item to a parent; the user does that on the board.
- Writing iterations, capacity or wiki pages.
- Filling PI hubs from iterations (later, with `pi-cadence`), and a timesheet connection.
- Level 4 (pushed input): belongs to `server`.

## Capabilities

### New Capabilities

- `connector-ado`: reading the backlog tool, and two narrow guarded writes.

### Modified Capabilities

- `role-po`: the backlog snapshot reads through the connector.

## Impact

- New: `plugins/asb-connector-ado/`.
- Changed: `asb-role-po` (`backlog-note`), `kit_contract.py`, the marketplace file, docs. The write
  rule and the write log in `shared/` are those of the connectors.
- Existing vaults: no change until the module is set up.
