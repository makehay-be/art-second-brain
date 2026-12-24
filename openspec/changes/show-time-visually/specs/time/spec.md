## ADDED Requirements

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
