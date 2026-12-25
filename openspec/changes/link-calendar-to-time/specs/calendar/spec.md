## ADDED Requirements

### Requirement: Start and end in a heading
A meeting heading that the day skill adds SHALL hold the start and end of the meeting. The skill SHALL NOT rename a heading of the same start and title that is already there.

#### Scenario: Meeting of an hour
- **WHEN** the user consents to adding a meeting from ten to eleven
- **THEN** its heading holds both times

#### Scenario: Heading without an end
- **WHEN** the note already holds that meeting with only its start
- **THEN** the heading stays as it is and no second one is added

### Requirement: Booked time is busy
With the time module on, the day and focus skills SHALL treat a booking with a start and end as taken time.

#### Scenario: Booked hour
- **WHEN** an hour is booked and the calendar holds nothing there
- **THEN** that hour is not a free slot

#### Scenario: Booking with only a duration
- **WHEN** a booking holds no start and end
- **THEN** the skill says that it is not counted as busy
