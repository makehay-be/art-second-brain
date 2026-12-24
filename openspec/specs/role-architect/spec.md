# role-architect Specification

## Purpose

Gives a System Architect the area branch, decision records, a catalogue of non-functional requirements and risk- and cost-driven architecture notes.

## Requirements

### Requirement: Role setup
The setup skill SHALL enable the architect role and create the architect area branch (vision and solution intent, architectural runway, quality and NFRs, alignment and guidance), the ADR folder, the NFR catalogue, a note that explains risk- and cost-driven architecture with its sources, and the ADR, NFR and enabler templates. It SHALL write only after the user consents to the plan and never overwrite a file.

#### Scenario: Role added to a minimal vault
- **WHEN** the user runs the setup skill and consents
- **THEN** the folders and templates exist, and the areas hub and conventions note name the role and its types

#### Scenario: Both roles
- **WHEN** the product owner role is also on
- **THEN** a shared area exists for work that serves both roles

#### Scenario: No minimal vault
- **WHEN** the vault has no kit configuration
- **THEN** the skill names the core setup skill and stops

### Requirement: Skills need the role
The adr, nfr and rcda skills SHALL stop when the architect role is not in the configuration or its templates are missing because the role setup has not run.

#### Scenario: Role not enabled
- **WHEN** the user runs one of these skills without the role
- **THEN** the skill stops and names the role setup skill

#### Scenario: Role chosen but not set up
- **WHEN** the role was chosen during core setup and the role setup has not run
- **THEN** the skill stops and names the role setup skill

### Requirement: Decision records
The adr skill SHALL write one note per decision in the ADR folder, numbered one above the highest existing number, with a one-sentence decision, context, at least two options including doing nothing, consequences and a condition to revisit. It SHALL mark missing facts as questions and write after consent.

#### Scenario: Next number
- **WHEN** the highest existing record is number 6
- **THEN** the new record is number 7

#### Scenario: Not yet accepted
- **WHEN** the decision is still proposed
- **THEN** the record has the configured value for idea as status

#### Scenario: Superseding
- **WHEN** the new record supersedes an older one
- **THEN** the older one gets the archived status and a line that links to the new one, and nothing else in it changes

#### Scenario: Analysis on an existing record
- **WHEN** the question of an rcda run is carried by a record
- **THEN** the result is added as a section and the decision is not rewritten

### Requirement: Measurable non-functional requirements
The nfr skill SHALL classify a requirement in an ISO 25010 category, state it with a metric, a target, a scope and a way to verify it, and report duplicates and conflicts in the catalogue before writing. It SHALL NOT invent a target.

#### Scenario: Vague requirement
- **WHEN** the user says only that something must be fast
- **THEN** the skill asks for the number or for who can give it

#### Scenario: Conflicting targets
- **WHEN** a requirement contradicts one in the catalogue with an overlapping scope
- **THEN** the skill flags the conflict before writing

#### Scenario: Review mode
- **WHEN** the user asks to review the catalogue
- **THEN** the skill reports per requirement whether it is measurable, has a target and has a verification, and writes nothing

### Requirement: Risk- and cost-driven architecture
The rcda skill SHALL offer the modes concern, decide, review and debt, and SHALL write the result, after consent, in the note that already carries the question. It SHALL NOT invent numbers or write to external systems.

#### Scenario: Method is linked
- **WHEN** the skill writes its result and the vault has the note that explains the method
- **THEN** the section links to that note

#### Scenario: No note carries the question
- **WHEN** no project hub, consideration or record is about the question
- **THEN** the skill proposes a new note and asks first

#### Scenario: Concern
- **WHEN** the user runs the concern mode
- **THEN** the result has the concern as a question without a solution, failure scenarios, risk and cost as orders of magnitude, a critical date and a decision level

#### Scenario: Decide
- **WHEN** the user runs the decide mode
- **THEN** the result has criteria, at least two options including doing nothing and one outside the box, a trade-off table and a one-sentence decision story

#### Scenario: Review of another person's text
- **WHEN** the user runs the review mode
- **THEN** the skill gives a briefing for the user and, apart from it, feedback for the author without internal codes or a score

#### Scenario: No basis for a number
- **WHEN** there is no stated basis for a risk or cost figure
- **THEN** the note says who can deliver it
