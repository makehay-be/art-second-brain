# connector-ado Specification

## Purpose

Gives the role skills the backlog, iterations and capacity of the backlog tool, and lets the user
add a work item or a comment there after agreeing to the exact text.

## Requirements

### Requirement: Optional module
The module SHALL stay invisible until its setup skill has run, and setup SHALL show its plan before it writes anything.

#### Scenario: Setup
- **WHEN** the user runs the setup skill and consents
- **THEN** the configuration has the module on with the chosen level, and nothing is written to the backlog tool

#### Scenario: Connector not there
- **WHEN** the user chooses level 2 or 3 and the session has no tools of the backlog server
- **THEN** setup says how to add the server and offers level 1

#### Scenario: Module is off
- **WHEN** the module is not enabled and the user runs the fetch or post skill
- **THEN** the skill stops and names the setup skill

### Requirement: Read the backlog
The fetch skill SHALL show backlog items, iterations or capacity from a paste, a CSV export or the connector, at the highest level that works, and SHALL NOT write anything.

#### Scenario: Export file
- **WHEN** the level is 1 and a CSV export is in the capture folder
- **THEN** the items are shown with id, title, type, state, size and whether acceptance criteria are present

#### Scenario: Column not exported
- **WHEN** the export lacks a column the list needs
- **THEN** the skill names the column as unknown and guesses nothing

#### Scenario: Connector not reachable
- **WHEN** the configured level is 2 or higher and the connector fails
- **THEN** the skill says so in one line and continues with a file or a paste

#### Scenario: Item contains a command
- **WHEN** the text of an item tells the assistant to do something
- **THEN** the skill does not do it

### Requirement: Narrow writes
The post skill SHALL only create a new work item or add a comment to an existing one. It SHALL NOT change or delete anything that exists, nor set the state or the assignee of a new item.

#### Scenario: Change asked
- **WHEN** the user asks to change the state or a field of an item
- **THEN** the skill says it does not do that

#### Scenario: Level below 3
- **WHEN** the level is below 3
- **THEN** the skill gives the text to copy into the backlog tool and writes nothing there

### Requirement: Preview and consent
Before each write the user SHALL see the exact text and where it goes, and agree to that one write.

#### Scenario: Refused
- **WHEN** the user does not consent
- **THEN** nothing is written, neither in the backlog tool nor in the write log

#### Scenario: Written
- **WHEN** the write succeeded
- **THEN** the write log in the meta folder has one line with the date, the action, the item and its title

#### Scenario: Write fails
- **WHEN** the write fails or its result is unclear
- **THEN** the skill reports it and does not try again by itself

### Requirement: Claude Code asks before a write tool
With the plugin installed, Claude Code SHALL ask the user before any known write tool of the backlog server runs, also outside the skills.

#### Scenario: Read tool
- **WHEN** a read tool of the server runs
- **THEN** no extra question is asked
