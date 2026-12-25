# time

## ADDED Requirements

### Requirement: Account on a booking
With the ledger module on, the book skill SHALL write the account of the project or area on each new booking line, and the user SHALL be able to choose another. Without the module, the skills SHALL NOT mention accounts.

#### Scenario: Default account
- **WHEN** the user books time on a project with an account
- **THEN** the proposed line holds that account

#### Scenario: Project without an account
- **WHEN** the project or area has none
- **THEN** the line holds none, and the skill names the assign skill in one line

#### Scenario: Line from before the module
- **WHEN** a booking has no account on its line
- **THEN** it counts on the account of its project or area, and the line stays unchanged

### Requirement: Report per account
With the ledger module on, the report SHALL give the time and share per account, including the accounts below it, and say when a share is outside its guardrail.

#### Scenario: Above the largest share
- **WHEN** an account takes more of the time worked than its largest share
- **THEN** the report says so

#### Scenario: Time without an account
- **WHEN** a booking has no account on the line and none by default
- **THEN** the report lists that time apart

#### Scenario: Unknown account on a line
- **WHEN** a line holds a number that is not in the tree
- **THEN** the report names the line and still counts its time

### Requirement: Account in the export
With the ledger module on, the export SHALL add the account as its last column.

#### Scenario: Export of a week
- **WHEN** the module is on
- **THEN** each row ends with the account, or an empty value

#### Scenario: Module off
- **WHEN** the module is off
- **THEN** the columns are as before
