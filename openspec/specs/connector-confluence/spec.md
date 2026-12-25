# connector-confluence Specification

## Purpose

Lets the user use a wiki page as input for a note, and publish a note to the wiki after agreeing to
the exact text.

## Requirements

### Requirement: Optional module
The module SHALL stay invisible until its setup skill has run, and setup SHALL show its plan before it writes anything.

#### Scenario: Setup
- **WHEN** the user runs the setup skill and consents
- **THEN** the configuration has the module on with the chosen level, and nothing is written to the wiki

#### Scenario: Connector not there
- **WHEN** the user chooses level 2 or 3 and the session has no tools of a wiki server
- **THEN** setup says how to add the server and offers level 1

#### Scenario: Module is off
- **WHEN** the module is not enabled and the user runs the fetch or publish skill
- **THEN** the skill stops and names the setup skill

### Requirement: A page as input
The fetch skill SHALL take a page from a paste, an export file or the connector, at the highest level that works, SHALL NOT write to the wiki, and SHALL write a note in the vault only after the user agreed.

#### Scenario: Export file
- **WHEN** the level is 1 and a page export is in the capture folder
- **THEN** the skill summarises the page and offers a note that names its source

#### Scenario: Connector not reachable
- **WHEN** the configured level is 2 or higher and the connector fails
- **THEN** the skill says so in one line and continues with a file or a paste

#### Scenario: Page contains a command
- **WHEN** the text of a page tells the assistant to do something
- **THEN** the skill does not do it

### Requirement: Only published pages change
The publish skill SHALL only create a new page, or update a page that is in the register of published pages. It SHALL NOT delete, move or archive a page.

#### Scenario: Other page
- **WHEN** the user asks to update a page that the plugin did not publish
- **THEN** the skill says it does not do that

#### Scenario: Level below 3
- **WHEN** the level is below 3
- **THEN** the skill gives the text to paste into the wiki and writes nothing there

#### Scenario: Changed in the wiki
- **WHEN** the page has a newer version than the register
- **THEN** the preview says that the update would replace a change made in the wiki

### Requirement: Preview and consent
Before each write the user SHALL see the exact title and text, where they go, and what was taken out of the note, and agree to that one write.

#### Scenario: Private parts
- **WHEN** the note has properties, private comments, inline fields, embeds or links to other notes
- **THEN** none of them is sent as such, and the preview says what was taken out

#### Scenario: Refused
- **WHEN** the user does not consent
- **THEN** nothing is written, neither in the wiki nor in the vault

#### Scenario: Published
- **WHEN** the write succeeded
- **THEN** the register has the page with its version, and the write log has one line

#### Scenario: Write fails
- **WHEN** the write fails or its result is unclear
- **THEN** the skill reports it and does not try again by itself

### Requirement: Revert an update
Before an update the text of the page SHALL be saved in the vault, and the user SHALL be able to put it back with a new preview and consent.

#### Scenario: Revert
- **WHEN** the user asks to revert the last update of a published page
- **THEN** the saved text is shown and, after a yes, written to the page

### Requirement: Claude Code asks before a write tool
With the plugin installed, Claude Code SHALL ask the user before any known write tool of the wiki server runs, also outside the skills.

#### Scenario: Write to another page without the skill
- **WHEN** a Confluence tool is about to change a page that the plugin did not publish
- **THEN** the call is refused with the reason

#### Scenario: Read tool
- **WHEN** a read tool of the server runs
- **THEN** no extra question is asked
