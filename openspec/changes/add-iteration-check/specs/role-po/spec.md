## ADDED Requirements

### Requirement: Iteration check
The iteration-check skill SHALL report for one iteration the days left, the items and size per state, the items without size or acceptance criteria and the items tagged as blocked, from pasted items, a CSV export or a read-only connector. It SHALL NOT write to the vault or the backlog tool, and SHALL NOT report per person.

#### Scenario: Several iterations in the data
- **WHEN** the items belong to more than one iteration and none was named
- **THEN** the skill asks which one

#### Scenario: Value not in the source
- **WHEN** the source gives no size, acceptance criteria or tags
- **THEN** the check that needs it is named as not done and nothing is guessed

#### Scenario: PI calendar
- **WHEN** the pi-cadence module is on and an iteration covers the day
- **THEN** the days left follow the PI note, and other dates of the backlog tool are named beside them

#### Scenario: Snapshot of this iteration
- **WHEN** a backlog snapshot note whose scope names the iteration exists
- **THEN** the skill reports the items added and removed since that snapshot

#### Scenario: No snapshot
- **WHEN** no such snapshot exists
- **THEN** the skill says that changes cannot be told and how to make a snapshot
