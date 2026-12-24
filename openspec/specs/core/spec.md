# core Specification

## Purpose

The minimal vault of the suite and the rules every module builds on: the PARA structure, the kit configuration, the setup, capture, new-note and triage skills, and the guard on Obsidian CLI calls.

## Requirements

### Requirement: Minimal vault setup
The setup skill SHALL create the folders for inbox, projects, areas, resources, archive, maps of content and meta with their hub notes, a capture folder in the inbox, an overhead area, a Home note, a conventions note, the note templates and the kit configuration. It SHALL need no Obsidian community plugin.

#### Scenario: Empty folder
- **WHEN** the user runs the setup skill in an empty folder and consents
- **THEN** the folders, notes, templates and kit configuration exist

#### Scenario: Questions before the first setup
- **WHEN** the folder has no kit configuration
- **THEN** the skill asks in one round for the roles, the folder names, the Obsidian plugins in use and whether to map existing field names

#### Scenario: Role chosen during setup
- **WHEN** the user picks a role
- **THEN** the configuration lists that role, and the skill names the setup skill of that role as a next step

#### Scenario: Live lists
- **WHEN** the user does not use Dataview
- **THEN** no note contains a Dataview query

### Requirement: Plan and consent before setup writes
A setup skill SHALL show what it would create, change and keep, and SHALL NOT write anything before the user consents.

#### Scenario: User refuses the plan
- **WHEN** the user does not consent
- **THEN** the folder is unchanged, without a kit configuration

### Requirement: Consent before writing
A skill SHALL show what it proposes and write only after consent. It SHALL ask in plain text at the end of the message that holds the proposal, not with a question tool, so the user sees what they agree to. A skill that only reads SHALL NOT ask. A skill that only records what the user just gave MAY write directly, and SHALL say what it wrote.

#### Scenario: Recording what the user said
- **WHEN** the user captures a short thought, adds a line to the daily note or asks for a note that does not change the structure of the vault
- **THEN** the note is written without a question and the user hears what was written

### Requirement: Existing files are never overwritten
Setup SHALL leave every existing file as it is and SHALL report a file that differs from what it would create.

#### Scenario: Setup run again
- **WHEN** setup runs on a vault that is already set up
- **THEN** only missing files are proposed, and the questions about roles and folders are not asked again

#### Scenario: Own Home note
- **WHEN** the vault already has a Home note with other content
- **THEN** the note is kept and reported as different

### Requirement: One configuration decides
Every skill SHALL take roles, modules, integration levels, folder names, the names of the common frontmatter fields, the type, status and role values and the marker letters from the kit configuration in the vault. Fields that only one module uses keep fixed names. On conflict the vault's own instructions come first, then the kit configuration, then the conventions note, then the plugin.

#### Scenario: Renamed field or folder
- **WHEN** the configuration maps a field name, a value or a folder to another name
- **THEN** new notes and queries use that name

#### Scenario: No configuration
- **WHEN** the user runs a skill other than core setup in a vault without a configuration
- **THEN** the skill stops and names the core setup skill

#### Scenario: Invalid configuration
- **WHEN** the configuration is not valid
- **THEN** the skill stops, says what is wrong and does not fall back to a default

#### Scenario: Older configuration
- **WHEN** a configuration was written before a module existed
- **THEN** it stays valid as long as that module is off

### Requirement: Modules that are off stay invisible
The suite SHALL NOT create, link to or mention notes, fields or folders of a module that is not enabled.

#### Scenario: Vault without optional modules
- **WHEN** only the minimal vault is set up
- **THEN** no note other than the kit configuration mentions daily notes, meetings, a ledger or time tracking

### Requirement: Integration levels step down
A skill whose integration level is not reachable SHALL step down, say so in one line and continue. Level 0, pasting into the chat, SHALL always work.

#### Scenario: Connector not reachable
- **WHEN** the configured level needs a connector that the session does not have
- **THEN** the skill continues with a lower level and says so

### Requirement: Changes to existing notes are surgical
A skill SHALL change an existing note only in the parts it needs, use only the configured values, and set the updated date on every note whose content it changes.

#### Scenario: Line added to a note
- **WHEN** a skill adds content to an existing note
- **THEN** the rest of the note is unchanged and its updated date is today

### Requirement: Capture into the inbox
The capture skill SHALL put a thought, link, pasted text or file into the inbox as a new note with title, type, status, dates, tags and source, keeping the user's words. It SHALL write without asking, unless the content is long or sensitive.

#### Scenario: Short thought
- **WHEN** the user captures one sentence
- **THEN** a note appears in the inbox and the user gets its name

#### Scenario: Long or sensitive content
- **WHEN** the material is long or sensitive
- **THEN** the skill shows it before writing

#### Scenario: Link behind a login
- **WHEN** the material is a link to a page that needs a login
- **THEN** the link is stored as source and the page is not fetched

### Requirement: New note in its home
The new-note skill SHALL create a note of a configured type from the vault's own template in the folder that belongs to that type. For a project it SHALL create the folder with its hub note.

#### Scenario: Project or area
- **WHEN** the user asks for a project or an area
- **THEN** the skill shows the path and frontmatter and writes after consent

#### Scenario: Other type
- **WHEN** the user asks for another core type
- **THEN** the skill writes the note directly

#### Scenario: Type of a role or a module
- **WHEN** the user asks for a role type, a daily or weekly note, or a note of a meeting
- **THEN** the skill points to the skill that makes it

### Requirement: Triage by responsibility
The triage skill SHALL propose for every inbox note a destination based on the responsibility it serves, with type, status and role, and SHALL move notes only after one round of consent.

#### Scenario: Whole inbox
- **WHEN** the user runs triage without a note name
- **THEN** one table shows each note, its destination and the reason, and the user can correct rows

#### Scenario: Project does not exist yet
- **WHEN** a note serves an outcome that has no project
- **THEN** the skill proposes the project

#### Scenario: Without the Obsidian CLI
- **WHEN** a note is moved without the CLI
- **THEN** the original is removed only after the user confirms, and the notes that linked to it are listed

### Requirement: Guard on Obsidian CLI calls
The plugin SHALL block Obsidian CLI calls that could hit the note that is open in Obsidian or that delete permanently. A call it cannot interpret SHALL run.

#### Scenario: Flag passed to the CLI
- **WHEN** a command passes a flag to the CLI
- **THEN** the command is blocked with the reason

#### Scenario: Change without a target
- **WHEN** a command that changes a note names no file or path
- **THEN** the command is blocked

#### Scenario: Permanent delete
- **WHEN** a command deletes permanently
- **THEN** the command is blocked

#### Scenario: Ordinary command
- **WHEN** a command is not a risky CLI call
- **THEN** it runs
