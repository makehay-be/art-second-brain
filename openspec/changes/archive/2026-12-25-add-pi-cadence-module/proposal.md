# Add the pi-cadence module

## Why

Teams on an Agile Release Train plan and deliver in Program Increments (PIs) and iterations, not in months. A Product Owner and a System Architect keep asking where the train is: which PI, which iteration, how much is left. The vault has no calendar for that, so PI objectives get a folder by hand and time can only be reported per week or per date range.

## What Changes

- New optional plugin `asb-pi-cadence`, which needs only the minimal vault. Three skills:
  - `setup` adds the module, a `PI` area with its hub note and a PI template;
  - `new-pi` writes one hub note per PI with its iterations, after consent;
  - `status` says which PI and iteration today (or another day) falls in, and what is left.
- The calendar of a PI is a table in its hub note, editable by hand. The skill proposes five iterations of two weeks, the last one for Innovation and Planning (IP); the user changes any of it.
- With the module on, `asb-time` reports and exports per PI or iteration.
- With the module on, `asb-role-po` puts the objectives of a PI in the folder of that PI. A PI note that already exists is extended, never duplicated.

### Out of scope

- PI Planning itself: capacity, velocity, the planning board and dependencies between teams.
- Reading PI and iteration dates from a backlog tool (a connector module).
- Mentioning the PI in daily and weekly notes.
- Moving existing PI folders.

## Capabilities

### New Capabilities

- `pi-cadence`: the calendar of PIs and iterations in the vault.

### Modified Capabilities

- `time`: a report or export can cover a PI or an iteration.
- `role-po`: where PI objectives are written when the calendar module is on.

## Impact

- New: `plugins/asb-pi-cadence/`, `shared/scripts/pi_calendar.py`.
- Changed: the list of available modules, and with it a patch version of every plugin; the conventions note of `asb-core`; `asb-time`; `asb-role-po`.
- Existing vaults: no change until the module is set up.
