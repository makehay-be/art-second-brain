# role-po Specification

## Purpose

Gives a Product Owner the area branch, dated backlog snapshots and PI objectives, without needing a connector.

## Requirements

### Requirement: Role setup
The setup skill SHALL enable the product owner role and create the product owner area branch (backlog management, team events, ART coordination, stakeholders), the ART-working resource folder and the PI objective and backlog snapshot templates. It SHALL write only after the user consents to the plan and never overwrite a file.

#### Scenario: Role added to a minimal vault
- **WHEN** the user runs the setup skill and consents
- **THEN** the folders and templates exist, and the areas hub and conventions note name the role and its types

#### Scenario: Both roles
- **WHEN** the architect role is also on
- **THEN** a shared area exists for work that serves both roles

#### Scenario: No minimal vault
- **WHEN** the vault has no kit configuration
- **THEN** the skill names the core setup skill and stops

### Requirement: Skills need the role
The backlog-note and pi-objectives skills SHALL stop when the product owner role is not in the configuration or its templates are missing because the role setup has not run.

#### Scenario: Role not enabled
- **WHEN** the user runs one of these skills without the role
- **THEN** the skill stops and names the role setup skill

#### Scenario: Role chosen but not set up
- **WHEN** the role was chosen during core setup and the role setup has not run
- **THEN** the skill stops and names the role setup skill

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

### Requirement: Draft PI objectives
The pi-objectives skill SHALL write one note per objective in a folder for the PI, phrased as a business outcome, marked committed or uncommitted, with features, dependencies and risks, after consent.

#### Scenario: Feature list as input
- **WHEN** the input is a list of features
- **THEN** the skill groups them under the outcomes they serve

#### Scenario: Business value not assigned
- **WHEN** no business value was assigned in planning
- **THEN** the field stays empty

### Requirement: Review PI objectives
The skill SHALL report per objective of a PI what weakens it, and SHALL NOT write.

#### Scenario: Feature-shaped objective
- **WHEN** an objective is a feature, cannot be measured, has no business value or has a dependency without an owner
- **THEN** the report names that weakness

### Requirement: Close a PI
The skill SHALL record the actual value per objective, set the objectives to done and compute predictability as the actual value of committed objectives divided by their planned value, with uncommitted objectives adding to the actual value only. It SHALL show the calculation and write after consent.

#### Scenario: Summary note
- **WHEN** the user consents to closing a PI
- **THEN** a summary note of the PI holds a table of the objectives with planned and actual value, the calculation and the percentage

#### Scenario: Summary note exists
- **WHEN** the summary note already exists
- **THEN** only the table and the predictability change

### Requirement: Objectives follow the PI calendar
With the pi-cadence module on, the pi-objectives skill SHALL write the objectives and the result of a PI in the folder of that PI, and SHALL keep one note per PI name.

#### Scenario: PI with a hub note
- **WHEN** the user closes a PI that has a hub note with iterations
- **THEN** the table of objectives and the predictability are added to that note, and its iterations stay

#### Scenario: Link upward
- **WHEN** objectives are drafted for a PI that has a hub note
- **THEN** they link up to that note

#### Scenario: Folder from before the module
- **WHEN** objectives of a PI already exist in a folder with its name
- **THEN** new objectives go in the same folder
