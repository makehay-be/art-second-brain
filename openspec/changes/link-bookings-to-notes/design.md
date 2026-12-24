# Design: link bookings to meetings and notes

## Context

A meeting is a level 3 heading under `## Meetings` in the daily note, usually with a start time: `### 10:30 Event bus sync`. It has no end time. A booking is one line under `## Time` in the same note.

## Goals / Non-Goals

**Goals:** type nothing twice, and go from a time slot to its notes and back with one click.

**Non-Goals:** filling in the day automatically, and any integration above level 0.

## Decisions

- **A separate field, `about`, for the link.** `for` says which project or area pays the time; `about` says where the notes are. Rejected: a loose link in the description, because a script cannot tell it from any other link.
- **The link points to the heading, not to a block code.** It is readable and leaves the meeting heading as it is. Rejected: a block code behind each heading, because it adds a code to text the user wrote. Consequence: when the user changes the heading by hand, the link breaks; `report` then names it.
- **The link leaves the colon out: `10:30` becomes `10 30`.** Older versions of Obsidian wrote heading links that way, and the newer matching ignores such punctuation according to a [report on the Obsidian forum](https://forum.obsidian.md/t/a-link-the-autocomplete-writes-to-a-heading-lands-on-an-earlier-heading-that-differs-only-in-punctuation/120807). The script ignores punctuation in the same way when it compares. Confirmed by hand in Obsidian.
- **The way back is one fixed link, `[[#Time|booked]]`,** and not a copy of the time slot. Rejected: repeating the times under the meeting, because the two would drift apart.
- **The end time is always asked.** The start of the next meeting may be offered as a choice, never filled in by itself.
- **Meetings typed by hand count too.** The script looks at headings under `## Meetings`, whoever wrote them. With the meetings module off, the skills do not look and do not mention it.
- **A meeting is booked when a booking links to its heading.** An existing booking at the same time without a link is offered for linking, so that it is not booked twice.

## Risks / Trade-offs

- [Two meetings on one day whose headings differ only in punctuation, or not at all] → the link goes to the first; the skill asks to change one heading.
- [A meeting is divided over two projects] → two bookings may link to the same meeting.
- [The line gets longer] → the field is optional, and the reading view of Obsidian shows the short name of the link.
