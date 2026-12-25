# copilot Specification

## Purpose

Keeps the plugins working in GitHub Copilot as well as in Claude Code, with guards that hold in
both, and claims support only where it was tried.

## Requirements

### Requirement: Skills work in GitHub Copilot
The plugins of the suite SHALL install from the same marketplace in Claude Code and GitHub Copilot CLI, and every skill SHALL find its scripts and the vault in both.

#### Scenario: Variables not filled in
- **WHEN** a tool shows a skill with the plugin variables unfilled
- **THEN** the skill says which folders to use instead

### Requirement: Guards hold in both tools
A guard SHALL refuse or ask in GitHub Copilot CLI for the same calls as in Claude Code, and SHALL show the reason.

#### Scenario: Dangerous Obsidian CLI call
- **WHEN** a call would fall back to the open note
- **THEN** it does not run and the reason is shown

#### Scenario: Write through a connector
- **WHEN** a tool of a connector server can change something
- **THEN** the user is asked first, and without a person to ask the call is refused

#### Scenario: Autopilot
- **WHEN** the tool would approve an action by itself
- **THEN** a write through a connector is refused with the way to allow it

### Requirement: Support is claimed only where tried
The documentation SHALL say per tool what is supported and SHALL NOT claim what was not tried.

#### Scenario: Surface without a trial run
- **WHEN** a tool or editor has had no trial run
- **THEN** the documentation does not list it as supported
