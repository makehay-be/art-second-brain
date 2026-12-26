## MODIFIED Requirements

### Requirement: Bookings proposed from meetings
With the meetings module or the calendar connector on, the book skill SHALL propose a booking for each meeting of the day that has none, with the start time of the meeting heading and its end time when the heading holds one. It SHALL NOT guess an end, a duration or a project or area.

#### Scenario: Day with two meetings
- **WHEN** the user runs the book skill without saying what to book, and the daily note has two meetings without a booking
- **THEN** the skill proposes two lines with their start times and links, and asks in one round for what is missing

#### Scenario: Heading with start and end
- **WHEN** a meeting heading holds a start and an end
- **THEN** the proposed line has that time range, and only the project or area is asked

#### Scenario: Meeting without a time
- **WHEN** the meeting heading holds no time
- **THEN** the skill asks for a start and end, or for a duration

#### Scenario: Meeting that is already booked
- **WHEN** a booking links to the meeting
- **THEN** the skill does not propose it again

#### Scenario: Same time, no link
- **WHEN** a booking without a link overlaps the start of a meeting
- **THEN** the skill offers to add the link to that booking and proposes no second one

#### Scenario: User skips a meeting
- **WHEN** the user does not want to book a proposed meeting
- **THEN** the skill leaves it out and writes the others

#### Scenario: Meetings module is off
- **WHEN** neither the meetings module nor the calendar connector is enabled
- **THEN** the skills neither look for meetings nor mention them

### Requirement: Meetings without a booking in the report
With the meetings module or the calendar connector on, the report for one day SHALL name the meetings that have no booking.

#### Scenario: One meeting not booked
- **WHEN** the user asks for the report of a day with one meeting that has no booking
- **THEN** the report names that meeting and suggests the book skill
