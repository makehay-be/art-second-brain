# Link the calendar to time bookings

## Why

The calendar writes only the start of a meeting, so booking it asks for the end again. Free slots
come from the calendar alone, so a booked hour still shows as free.

## What Changes

- A heading from the calendar holds start and end. A heading that is already in the note is
  recognised by start and title and is never renamed, because bookings link to it.
- The book skill proposes the meetings of the day also with only the calendar connector on, and
  takes their start and end.
- With the time module on, a booking with a start and end makes that time busy. A booking with
  only a duration cannot be placed, and the day skill says so.

### Out of scope

- Booking without being asked, and guessing the project or area.
- Changing calendar events, and private events (they still get no heading).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `time`: meetings are proposed with the meetings module or the calendar connector.
- `calendar`: headings with an end time; bookings count as busy.

## Impact

- `asb-connector-calendar`, `asb-time`, `asb-meetings`; the reading of booking lines moves to
  `shared/`, so every plugin gets a new version.
- Existing notes: nothing is rewritten.
