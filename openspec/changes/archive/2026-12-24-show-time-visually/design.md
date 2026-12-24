# Design: show booked time as pictures

## Context

Four ways to draw were compared in one test note: a Mermaid timeline, a Mermaid treemap, an SVG file, and SVG code inside the note. The SVG file was preferred.

## Goals / Non-Goals

**Goals:** see a day or a week at a glance, in the note itself, without a community plugin and on a phone too.

**Non-Goals:** an interactive dashboard, and a second place for the numbers.

## Decisions

- **An SVG file, drawn by the script with the standard library.** Rejected: Mermaid, because its treemap depends on the Mermaid version inside Obsidian and gives little control over labels. Rejected: SVG code inside the note, because it puts a long line of code in text the user edits.
- **One folder, `Time-views`, in the journal folder.** Rejected: next to the daily note, because the list of days would then hold two files per day.
- **The file name is fixed per day or week.** Drawing again replaces the picture. This is the one file the module overwrites: it holds nothing that is not in the bookings.
- **`show` pauses once, for the line in the note.** When that line is there already, it draws again without asking.
- **The picture is narrow, 480 wide, with letters of 14 and up.** A phone scales a wider picture down until the text is unreadable. The name of a project stands above its bars for the same reason.
- **The picture brings its own light background.** A picture file cannot see whether Obsidian is dark or light.
- **Every box carries its name and time as text**, so that colour never carries meaning alone. A box too small for its text gets a number, and its name is under the picture. A box too narrow for a number is named there as well.
- **A project keeps its colour within a picture and from week to week** as long as the time plan and the list of projects do not change: colours follow the order of the time plan, then the alphabet. When two in one picture would share a colour, the later one takes the next free colour. With more than eight, colours repeat.
- **Time without a start and end** cannot be placed on the hours. The timeline names it under the rows.
- **Time not worked**, such as leave, is left out of the treemap and named under it, as in the report.

## Risks / Trade-offs

- [The picture is older than the bookings] → `book` renews it, and the picture shows the total it was drawn from, so that a difference with the report is visible.
- [Many small projects in one week] → everything under 2% goes into one box, "Other", with the names under the picture.
- [Two bookings of one project overlap] → they are drawn half as high, one above the other.
- [A picture file needs sync] → a phone shows it only when the vault syncs SVG files.
