# pi-cadence Specification

## Purpose

Keeps the calendar of Program Increments and iterations in the vault, so the user and the other modules know which PI and iteration a date falls in.

## Requirements

### Requirement: Optional module on the minimal vault
The module SHALL need only the minimal vault, SHALL stay invisible until its setup skill has run, and SHALL NOT overwrite an existing file.

#### Scenario: Setup with consent
- **WHEN** the user consents to the plan that setup shows
- **THEN** the configuration has the module on, and the PI area and the PI template exist

#### Scenario: No minimal vault
- **WHEN** the vault has no kit configuration
- **THEN** the skill names the core setup skill and stops

### Requirement: One hub note per PI
The new-pi skill SHALL write one hub note for a PI with a table of its iterations, each with a start and end date, after showing the dates and getting consent.

#### Scenario: Proposed iterations
- **WHEN** the user gives a name and a start date only
- **THEN** the skill proposes five iterations of two weeks with the last one marked IP, and writes nothing before consent

#### Scenario: Other length
- **WHEN** the user gives another number or length of iterations, or no IP iteration
- **THEN** the table follows it

#### Scenario: Missing start date
- **WHEN** the user gives no start date
- **THEN** the skill asks, and does not guess

#### Scenario: PI note that already exists
- **WHEN** a note of that PI already exists without iterations
- **THEN** the skill adds the table to that note and leaves the rest of it unchanged

#### Scenario: Found from the PI area note
- **WHEN** a PI gets its calendar
- **THEN** the PI area note links to it, and to any other PI with a calendar that it does not link yet, without a community plugin

#### Scenario: Calendar that already exists
- **WHEN** the PI already has a table of iterations
- **THEN** the skill shows it and writes nothing

#### Scenario: PI without a calendar
- **WHEN** the vault holds a PI folder or PI objectives without a table of iterations
- **THEN** the skill names that PI and does not say that there are no other PIs

#### Scenario: Overlapping dates
- **WHEN** the proposed dates overlap another PI
- **THEN** the skill names that PI before asking for consent

### Requirement: Where we are
The status skill SHALL report, for today or a date the user names, the PI, the iteration, the day within it and the days left in both, and SHALL NOT write.

#### Scenario: Inside an iteration
- **WHEN** the date falls in an iteration
- **THEN** the report names the PI and the iteration, with their end dates and what is left in calendar days and weekdays

#### Scenario: Between PIs or iterations
- **WHEN** the date falls in no iteration
- **THEN** the report says so and names what came before and what comes next

#### Scenario: No calendar yet
- **WHEN** no PI has a table of iterations
- **THEN** the report names the new-pi skill

#### Scenario: Table with an error
- **WHEN** a table has a date that cannot be read, or iterations that overlap or are out of order
- **THEN** the report names the note and the line, and leaves that PI out
