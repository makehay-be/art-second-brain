# Changelog

## 0.6.0 (2026-12-25)

- In GitHub Copilot the skills now take the folder you opened as the vault, not the assistant's own session folder.
- Meetings that the calendar connector put in the daily note are proposed for booking, also without the meetings module, with their start and end.

## 0.5.5 (2026-12-25)

- Works in GitHub Copilot: each skill says how to find its folders when the plugin variables are not filled in.

## 0.5.4 (2026-12-25)

- Shared code of the connectors added; no change in behaviour.

## 0.5.3 (2026-12-25)

- Shared scripts: the Confluence connector is a known module, with the write rule and the write log of the connectors.

## 0.5.2 (2026-12-25)

- Updated shared files (calendar connector).

## 0.5.1 (2026-12-25)

- Updated shared scripts: switching a module or role on also sets `updated` in Kit-Config.

## 0.5.0 (2026-12-25)

- With the ledger module, a booking carries its account (`[ledger:: …]`), the report gets a table per account with guardrails, and the export a last column.

## 0.4.0 (2026-12-24)

- With the pi-cadence module, `report` and the export take a PI or an iteration as their period (`--pi`, `--iteration`).

## 0.3.0 (2026-12-24)

- New skill `show`: draws a day as a timeline and a week as a treemap, as an SVG file that the daily or weekly note shows.
- `book` draws the existing pictures of that day and week again.
- `report` ignores a line in the time section that only shows a picture, and gives the share of each project or area.

## 0.2.1 (2026-12-24)

- A skill asks for consent in plain text below its full proposal, not with a question dialog that can hide it.

## 0.2.0 (2026-12-24)

- A booking can link to a meeting heading or a note, with the optional field `about`.
- `book` proposes the meetings of the day that are not booked yet, and links the meeting back to the time section.
- `report` names meetings without a booking (one day) and links that do not exist.

## 0.1.1 (2026-12-24)

- Updated shared workflow and scripts.

## 0.1.0 (2026-12-24)

- First version.
