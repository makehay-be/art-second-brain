## Purpose

Lets the user book time in the daily note, on the same projects and areas as the notes, and see where the time went.

## ADDED Requirements

### Requirement: Optional module on top of the journal
The module SHALL need the journal module, SHALL stay invisible until its setup skill has run, and SHALL NOT overwrite an existing file.

#### Scenario: Journal is off
- **WHEN** the user runs the setup skill and the journal module is off
- **THEN** the skill stops and names the setup skill of the journal

#### Scenario: Setup with consent
- **WHEN** the user consents to the plan that setup shows
- **THEN** the configuration has the module on and the time plan note exists

### Requirement: Booking in the daily note
A booking SHALL be one line in the daily note of that day, with a time range or a duration, a description, exactly one project or area, and an optional work item.

#### Scenario: Booking in words
- **WHEN** the user says "refinement from nine to half past ten, item 1234"
- **THEN** the skill proposes the full line with a project or area, and writes it after consent

#### Scenario: Missing time or target
- **WHEN** the time is missing or no project or area clearly fits
- **THEN** the skill asks, and does not guess

#### Scenario: Several bookings at once
- **WHEN** the user describes a whole day
- **THEN** the skill proposes all lines in one overview and asks for consent once

#### Scenario: Booking typed by hand
- **WHEN** the user typed a booking in the agreed form
- **THEN** the report counts it like any other

### Requirement: Checks on bookings
The report SHALL name overlaps, gaps between time ranges, targets that do not exist, and lines under the time heading that it cannot read. It SHALL NOT change them.

#### Scenario: Overlap
- **WHEN** two time ranges on one day overlap
- **THEN** the report names both lines and counts each in full

#### Scenario: Unreadable line
- **WHEN** a line under the time heading is not a valid booking
- **THEN** the report shows the line and says that it is not in the totals

### Requirement: Day total
The report SHALL show the total of a day, and the total per project or area.

#### Scenario: Today
- **WHEN** the user asks for the total without a date
- **THEN** the report covers today

### Requirement: Planned versus actual
The report SHALL compare the share of time per target with the time plan, for an ISO week or a period the user names. Time marked as not worked SHALL NOT count in the shares.

#### Scenario: Week with a day of leave
- **WHEN** the week holds a day booked on a target marked as not worked
- **THEN** the shares are calculated over the remaining time, and the leave is listed apart

#### Scenario: Target without a plan
- **WHEN** time was booked on a target that is not in the plan
- **THEN** the report lists it as unplanned

### Requirement: Export block
The report SHALL give, on request, a block with one row per booking for the chosen period, in a fixed column order, and SHALL NOT send it anywhere.

#### Scenario: Export of a week
- **WHEN** the user asks for an export of a week
- **THEN** the chat shows a block that can be copied, in order of date and time

#### Scenario: Unreadable lines in the period
- **WHEN** the period holds lines that are not valid bookings
- **THEN** the export leaves them out and the skill says how many
