# ledger Specification

## Purpose

Lets the user keep a tree of numbered accounts over the projects and areas of the vault, and see how time divides over them and whether that stays within the agreed bounds.

## Requirements

### Requirement: Optional module on the minimal vault
The module SHALL need only the minimal vault, SHALL stay invisible until its setup skill has run, and SHALL NOT overwrite an existing file.

#### Scenario: Setup with consent
- **WHEN** the user consents to the plan that setup shows
- **THEN** the configuration has the module on and the `Ledger` note exists

#### Scenario: No accounts given
- **WHEN** the user gives no accounts
- **THEN** the table stays empty, and the skill invents none

### Requirement: Account tree
The `Ledger` note SHALL hold one table of accounts with number, name, parent and optional smallest and largest share, which the user can edit by hand.

#### Scenario: Table with an error
- **WHEN** a number occurs twice, a parent does not exist, parents form a circle, or a share is not a percentage
- **THEN** the skills name the line

### Requirement: Account of a project or area
The assign skill SHALL write the account of a project or area into that note after consent, and SHALL change nothing else in it except the date of change.

#### Scenario: Folder below
- **WHEN** a note lies in a folder below a project or area with an account and has none of its own
- **THEN** it has that account

#### Scenario: Unknown account
- **WHEN** the user assigns a number that is not in the tree
- **THEN** the skill says so and writes nothing

#### Scenario: Earlier bookings
- **WHEN** the account of a project or area changes and the time module is on
- **THEN** the skill says that booking lines without an account follow the new one

### Requirement: Overview
The overview skill SHALL show the tree, the projects and areas per account and those without one, and SHALL NOT write.

#### Scenario: Unlinked project
- **WHEN** an active project has no account
- **THEN** the overview names it
