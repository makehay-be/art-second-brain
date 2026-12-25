# time Specification

## Purpose

Lets the user book time in the daily note, on the same projects and areas as the notes, and see where the time went.

## Requirements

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

### Requirement: Timeline of a day
The show skill SHALL draw the bookings of one day as a timeline, with one row per project or area and each booking on the hours it took.

#### Scenario: Normal day
- **WHEN** the user asks to show a day that has bookings with a start and end
- **THEN** the picture has a row with the name and total of each project or area, and the total of the day

#### Scenario: Booking without a start and end
- **WHEN** a booking holds only a duration
- **THEN** the picture names it with its duration under the rows, and counts it in the totals

#### Scenario: Overlap
- **WHEN** two bookings of the same project or area overlap
- **THEN** both stay visible

### Requirement: Treemap of a week
The show skill SHALL draw the bookings of one ISO week as a treemap, with one box per project or area, sized by its time. Time marked as not worked SHALL NOT have a box.

#### Scenario: Same numbers as the report
- **WHEN** the user shows a week and asks for the report of the same week
- **THEN** the hours and shares in both are the same

#### Scenario: Week with leave
- **WHEN** the week holds time marked as not worked
- **THEN** the picture names that time under the boxes

#### Scenario: Many small projects
- **WHEN** several projects or areas each took less than 2% of the week
- **THEN** they share one box, and their names are under the picture

### Requirement: Picture in the note
The picture SHALL be a file in the vault that Obsidian shows without a community plugin. The skill SHALL add it to the daily or weekly note once, after consent.

#### Scenario: First picture of a day
- **WHEN** the user consents
- **THEN** the picture file exists, and the daily note shows it at the end of the time section

#### Scenario: Shown again
- **WHEN** the note already shows the picture and the user asks for it again
- **THEN** the file is drawn again, and the note still holds one line for it

#### Scenario: Weekly note is missing
- **WHEN** the user shows a week that has no weekly note
- **THEN** the skill says so and creates the note only after consent

#### Scenario: Nothing booked
- **WHEN** the day or week has no bookings
- **THEN** the skill says so and writes nothing

### Requirement: Picture follows a booking
When a day or its week already has a picture, the book skill SHALL draw it again after it writes a booking on that day. It SHALL NOT create a first picture.

#### Scenario: Day with a picture
- **WHEN** a booking is added to a day that has a picture
- **THEN** the picture shows the new booking

#### Scenario: Week with a picture
- **WHEN** a booking is added to a day in a week that has a picture
- **THEN** the treemap of that week shows the new booking

#### Scenario: Day without a picture
- **WHEN** a booking is added to a day that has no picture
- **THEN** no picture is made

### Requirement: Picture line is not a booking
A line in the time section that only shows a picture SHALL NOT count as a booking and SHALL NOT be reported as unreadable.

#### Scenario: Report of a day with a picture
- **WHEN** the user asks for the report of a day whose time section holds a picture
- **THEN** the report does not mention that line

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
