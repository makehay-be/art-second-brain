# time

## ADDED Requirements

### Requirement: Report and export per PI or iteration
With the pi-cadence module on, the report and the export SHALL accept a PI or an iteration as their period. Without the module, the skills SHALL NOT mention PIs.

#### Scenario: Current PI
- **WHEN** the user asks where the time of this PI went
- **THEN** the report covers the first up to the last day of the PI that today falls in, and names it

#### Scenario: One iteration
- **WHEN** the user names a PI and an iteration
- **THEN** the report covers the dates of that iteration

#### Scenario: No PI on that day
- **WHEN** the user asks for the current PI and no PI covers today
- **THEN** the skill says so and names the PIs it knows
