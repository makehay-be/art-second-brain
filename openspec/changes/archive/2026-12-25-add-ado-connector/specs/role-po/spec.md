## MODIFIED Requirements

### Requirement: Backlog snapshot
The backlog-note skill SHALL turn pasted items, a CSV export or items read through a connector into a dated snapshot note with id, title, type, status, size and readiness per item, observations and actions. It SHALL NOT write to the backlog tool.

#### Scenario: Spreadsheet file
- **WHEN** the export is a spreadsheet file
- **THEN** the skill asks for a CSV export

#### Scenario: Missing information
- **WHEN** an item has no acceptance criteria, size or known dependencies
- **THEN** the note says what is missing and nothing is guessed

#### Scenario: Earlier snapshot
- **WHEN** an earlier snapshot of the same team or backlog exists
- **THEN** the skill reports new, removed, changed and stuck items

#### Scenario: Consent
- **WHEN** the skill has read the items
- **THEN** it shows the table, gaps and observations and writes after consent

#### Scenario: Higher level configured
- **WHEN** the level for the backlog tool is 2 or higher and the session has a connector for it
- **THEN** the skill reads the items through it, read-only
