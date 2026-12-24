# journal Specification

## Purpose

Daily and weekly notes with markers that catch actions, decisions, questions, risks and facts while writing, and a sweep that brings them to their home.

## Requirements

### Requirement: Optional module
The module SHALL stay invisible until its setup skill has run. Setup SHALL create the journal folder with its hub note, the daily and weekly templates and the journal conventions, add the journal to the Home and conventions notes, write only after consent and never overwrite a file.

#### Scenario: Setup
- **WHEN** the user runs the setup skill and consents
- **THEN** the module is on and the folder, templates and conventions exist

#### Scenario: Own marker letters
- **WHEN** the user chooses other letters during setup
- **THEN** the configuration holds them and every journal skill uses them

#### Scenario: Module is off
- **WHEN** the module is not enabled and the user runs the daily, weekly or sweep skill
- **THEN** the skill stops and says the module is not enabled

### Requirement: Markers
The journal SHALL know seven markers: action, candidate, waiting-for, decision, question, risk and fact, the last with an optional subtype. Only an action SHALL be a checkbox. The letters SHALL come from the configuration.

#### Scenario: Action or candidate
- **WHEN** the user adds own work without a due date or planned moment
- **THEN** it is written as a candidate, not as an action

#### Scenario: Unsure subtype
- **WHEN** the skill cannot tell what a fact is about
- **THEN** the fact is written without a subtype

### Requirement: Daily note
The daily skill SHALL create the note of a day from the vault's template when it is missing, and add what the user says in their own words, without inventing an owner or a date. It SHALL add without asking and say which marker each line got.

#### Scenario: Text given
- **WHEN** the user gives a decision and a note
- **THEN** the decision is marked and the other line goes under notes or reflections

#### Scenario: No text
- **WHEN** the user gives no text
- **THEN** the skill shows the actions that are overdue or due today, the other open actions and the waiting-for items, and copies none of them into the note

#### Scenario: Existing note
- **WHEN** the note of that day exists
- **THEN** it is not overwritten

### Requirement: Weekly note
The weekly skill SHALL propose a look back, the open actions, the decisions, risks and questions of that week and at most three points for the next, and write after consent. Each item SHALL appear once.

#### Scenario: Line taken from a daily note
- **WHEN** an item from a daily note is put in the weekly note
- **THEN** it is a link to that day with the text, without its marker and without a second checkbox

#### Scenario: Week already written
- **WHEN** the weekly note already has content
- **THEN** it is updated, not overwritten

### Requirement: Sweep
The sweep skill SHALL propose for each open marker line up to a date a destination or an outcome, in one table, and apply after one round of consent. Actions stay where they are.

#### Scenario: Line moved
- **WHEN** the user accepts to move a line to a project, area or resource note
- **THEN** the destination gets a dated line and the journal line stays, closed with a mark and a link

#### Scenario: Line dropped
- **WHEN** a line is dropped
- **THEN** the journal line is closed with the date and the reason

#### Scenario: Candidate promoted
- **WHEN** a candidate gets a date or moment
- **THEN** the line itself becomes an action and no second line is added

#### Scenario: No destination fits
- **WHEN** no note fits a line
- **THEN** the line stays open, and no project is created for one line

#### Scenario: Sensitive fact
- **WHEN** a line concerns absence, capacity or a sensitive personal matter
- **THEN** the skill proposes to drop it

#### Scenario: Closed line
- **WHEN** the sweep runs again
- **THEN** closed lines are not listed

### Requirement: Open points
A question or risk that gets a home SHALL be able to become an open point with a code made of a context and the next free number in the whole vault.

#### Scenario: Second point in a context
- **WHEN** the vault already holds the first open point of a context
- **THEN** the next one gets number 2
