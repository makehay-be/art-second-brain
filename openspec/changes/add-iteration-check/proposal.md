# Add the iteration check

## Why

The Product Owner role stops at PI objectives and a dated backlog snapshot. Nothing says how the
running iteration stands.

## What Changes

- New skill `iteration-check` in `asb-role-po`: days left; items and size per state; items without
  size or acceptance criteria; items tagged as blocked; items added or removed since the last
  backlog snapshot of this iteration.
- It takes pasted items, a CSV export or the user's own connector (read-only), as `backlog-note`
  does, and writes nothing.

### Out of scope

- Writing a note, or changing anything in the backlog tool.
- A view per person, velocity, burndown.
- A check against a team's own Definition of Ready, stand-up preparation, planning.
- Steps in the day and week rhythm.

## Capabilities

### Modified Capabilities

- `role-po`: the iteration check.
