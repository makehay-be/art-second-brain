# Show booked time as pictures

## Why

A report gives the numbers of a day or week as text and tables. It takes reading to see how the day was cut up, or which project took most of the week. A picture in the note shows that at a glance, also when the user reads the note back later.

## What Changes

- **A new skill, `/asb-time:show`**, draws one of two pictures:
  - for a **day**, a timeline: one row per project or area, with the bookings on the hours they took;
  - for a **week**, a treemap: one box per project or area, with its hours and share of the time worked.
- **The picture is an SVG file** in the folder `Time-views` inside the journal folder: `2027-03-15-time.svg` for a day, `2027-W11-time.svg` for a week.
- **The note shows it.** After consent, the daily note gets `![[2027-03-15-time.svg]]` at the end of `## Time`. The weekly note gets the treemap under a `## Time` heading at its end. No community plugin is needed.
- **The picture follows the bookings.** When a day or its week already has a picture, `book` draws it again after it writes a booking. For anything else, such as a line changed by hand, the user runs `show` again.
- **The report ignores the line with the picture.** Today it would call it an unreadable booking.

### Out of scope

- A month, a PI or a free period. They have no journal note to show the picture in.
- Planned against actual in the picture. `report` already has that table.
- Clickable boxes. Obsidian shows a picture file without its links; the links stay in the booking lines right above it.
- A picture that is drawn without being asked for.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `time`: a day can be shown as a timeline and a week as a treemap.

## Impact

- Changed: `bookings.py` (a `draw` command, and the picture line in the time section), and the skill `book`.
- New: the skill `show`.
- Not changed: the configuration, the other modules and the export.
- Existing vaults: nothing to set up. The folder appears with the first picture.
