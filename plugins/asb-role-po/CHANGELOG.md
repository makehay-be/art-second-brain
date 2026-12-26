# Changelog

## 0.2.7 (2026-12-25)

- In GitHub Copilot the skills now take the folder you opened as the vault, not the assistant's own session folder.
- Shared code for reading bookings added; no change in behaviour.

## 0.2.6 (2026-12-25)

- Works in GitHub Copilot: each skill says how to find its folders when the plugin variables are not filled in.

## 0.2.5 (2026-12-25)

- `backlog-note` reads a CSV export with a script, and at level 2 or higher through your connector.

## 0.2.4 (2026-12-25)

- Shared scripts: the Confluence connector is a known module, with the write rule and the write log of the connectors.

## 0.2.3 (2026-12-25)

- Updated shared files (calendar connector).

## 0.2.2 (2026-12-25)

- Updated shared scripts: switching a module or role on also sets `updated` in Kit-Config.

## 0.2.1 (2026-12-25)

- Updated shared scripts.

## 0.2.0 (2026-12-24)

- With the pi-cadence module, `pi-objectives` writes the objectives and the result of a PI in the folder of that PI, and extends its note.
- The result of a PI has an `## Objectives` heading; the predictability calculation is worded unambiguously (all actual value ÷ planned committed value); closing writes nothing before consent.

## 0.1.6 (2026-12-24)

- A skill asks for consent in plain text below its full proposal, not with a question dialog that can hide it.

## 0.1.5 (2026-12-24)

- A skill stops when the role setup has not run.
- `backlog-note` asks for a CSV export of a spreadsheet.

## 0.1.4 (2026-12-24)

- Updated shared scripts (time module).

## 0.1.3 (2026-12-24)

- Updated shared scripts (meetings module).

## 0.1.2 (2026-12-24)

- Setup no longer enables the role before consent.
- Closing a PI keeps the predictability in a PI summary note.

## 0.1.1 (2026-12-24)

- Updated shared configuration script (journal module).

## 0.1.0 (2026-11-22)

- First version.
