# Changelog

## 0.1.3 (2026-12-25)

- In GitHub Copilot the skills now take the folder you opened as the vault, not the assistant's own session folder.
- Shared code for reading bookings added; no change in behaviour.

## 0.1.2 (2026-12-25)

- Works in GitHub Copilot: each skill says how to find its folders when the plugin variables are not filled in.
- The hook that asks before a write now also works with the tool names of GitHub Copilot CLI and VS Code.
- In Copilot's Autopilot, or when Copilot approves by itself, a write is refused.

## 0.1.1 (2026-12-25)

- Shared code of the connectors added; no change in behaviour.

## 0.1.0 (2026-12-25)

- First version: `setup`, `fetch` and `publish`, and a hook that asks before a write tool of the server runs and refuses a write to a page not published from the vault.
