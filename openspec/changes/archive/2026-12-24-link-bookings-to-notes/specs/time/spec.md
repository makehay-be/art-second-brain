## ADDED Requirements

### Requirement: Link from a booking to its notes
A booking SHALL be able to hold one optional link to a meeting heading in the same daily note or to a note. A booking without the link SHALL stay valid.

#### Scenario: Booking about a note
- **WHEN** the user books time and names the note they worked on
- **THEN** the proposed line links to that note, next to the project or area

#### Scenario: Booking from before this change
- **WHEN** a booking has no such link
- **THEN** it counts as before, and nothing is added to it

#### Scenario: Broken link
- **WHEN** a booking links to a heading or note that does not exist
- **THEN** the report names the booking and still counts its time

### Requirement: Bookings proposed from meetings
With the meetings module on, the book skill SHALL propose a booking for each meeting of the day that has none, with the start time of the meeting heading. It SHALL NOT guess the end, the duration or the project or area.

#### Scenario: Day with two meetings
- **WHEN** the user runs the book skill without saying what to book, and the daily note has two meetings without a booking
- **THEN** the skill proposes two lines with their start times and links, and asks in one round for the end or duration and the project or area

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
- **WHEN** the meetings module is not enabled
- **THEN** the skills neither look for meetings nor mention them

### Requirement: Way back from the meeting
When a booking for a meeting is written, the skill SHALL add one link to the time section under that meeting's heading, and SHALL leave the rest of the meeting unchanged.

#### Scenario: Meeting booked twice
- **WHEN** a second booking for the same meeting is written
- **THEN** the meeting still holds one link to the time section

### Requirement: Meetings without a booking in the report
With the meetings module on, the report for one day SHALL name the meetings that have no booking.

#### Scenario: One meeting not booked
- **WHEN** the user asks for the report of a day with one meeting that has no booking
- **THEN** the report names that meeting and suggests the book skill

### Requirement: Export stays the same
The export block SHALL keep its columns and SHALL leave the link out.

#### Scenario: Export of a linked booking
- **WHEN** a booking in the period links to a meeting
- **THEN** its row holds the same columns as any other row, without the link
