# Design

## Decisions

- **In `asb-role-po`,** which already reads a CSV export and the PI calendar, so that it works
  without a connector. Rejected: a skill of the connector, and a new module.
- **A script counts** items, sizes and days, so that the figures can be tested.
- **The dates come from the PI note** when `pi-cadence` is on; dates from the backlog tool are
  shown when they differ. Without either, the days left are unknown.
- **Changes are told against a snapshot note** whose scope names the iteration. It is the only
  history in the vault.
- **Tasks are counted apart:** they carry no size or acceptance criteria of their own.

## Risks / Trade-offs

- [States and "blocked" differ per process] -> states are shown as the data names them; blocked is a
  tag or a state that says so, and otherwise unknown.
- [A snapshot with another scope name is not found] -> the skill says how to make one.
- [Not tried against a real backlog service] -> said in the pull request.
