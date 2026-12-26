# Changelog

## 0.2.0 (2026-12-25)

- In GitHub Copilot the skills now take the folder you opened as the vault, not the assistant's own session folder.
- Meeting headings hold start and end. A heading that is already there is never renamed.
- With the time module, a booked hour is no longer shown as free.
- `day` always writes the events it just read to the file it computes from, never an earlier one.

## 0.1.3 (2026-12-25)

- Works in GitHub Copilot: each skill says how to find its folders when the plugin variables are not filled in.
- The hook that asks before a write now also works with the tool names of GitHub Copilot CLI and VS Code.
- In Copilot's Autopilot, or when Copilot approves by itself, a write is refused.

## 0.1.2 (2026-12-25)

- Shared code of the connectors added; no change in behaviour.

## 0.1.1 (2026-12-25)

- Shared scripts: the Confluence connector is a known module, with the write rule and the write log of the connectors.

## 0.1.0 (2026-12-25)

- First version.
