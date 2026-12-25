## ADDED Requirements

### Requirement: Optional module on top of the journal
The rhythm SHALL need the journal module and no other. It SHALL keep no notes, settings or state of its own.

#### Scenario: Journal is off
- **WHEN** the journal module is off and the user runs a rhythm skill
- **THEN** the skill stops and names the setup skill of the journal

### Requirement: Steps of the modules that are on
A rhythm skill SHALL run a step only when its module is on, and SHALL NOT mention a module that is off.

#### Scenario: Journal alone
- **WHEN** only the journal is on and the user starts the day
- **THEN** the only step is the daily note with what is due

#### Scenario: Module on but not installed
- **WHEN** a module is on and its skill is not available in the session
- **THEN** the skill says so in one line and goes on

### Requirement: Order and control
The skills SHALL run their steps one at a time in a fixed order, and the user SHALL be able to skip a step or stop.

#### Scenario: Day start
- **WHEN** the user starts the day with the calendar and PI modules on
- **THEN** the daily note comes first, then the meetings, then the place in the PI

#### Scenario: Skip
- **WHEN** the user says to skip a step
- **THEN** nothing of that step is written and the next step starts

### Requirement: Consent stays with the step
A step SHALL write only the way its skill does on its own. A yes SHALL count for that step only.

#### Scenario: Book at the end of the day
- **WHEN** the day close reaches the booking step
- **THEN** the lines are shown first and written after a yes

### Requirement: Week start only reads
The week start SHALL change no note.

#### Scenario: Monday morning
- **WHEN** the user starts the week
- **THEN** last week's focus points and what is due are shown and nothing changes
