# role-po

## ADDED Requirements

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
