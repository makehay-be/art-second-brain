# Changelog

## 0.1.3 (2026-12-25)

- `setup` and `publish` describe the guard for Claude Code and GitHub Copilot alike.
- `publish`: a yes publishes exactly the text in the preview; a change the skill proposes is applied only when you ask for it, with a new preview.

## 0.1.2 (2026-12-25)

- Works in GitHub Copilot: each skill says how to find its folders when the plugin variables are not filled in.
- The hook that asks before a write now also works with the tool names of GitHub Copilot CLI and VS Code.
- In Copilot's Autopilot, or when Copilot approves by itself, a write is refused.

## 0.1.1 (2026-12-25)

- Shared code of the connectors added; no change in behaviour.

## 0.1.0 (2026-12-25)

- First version: `setup`, `fetch` and `publish`, and a hook that asks before a write tool of the server runs and refuses a write to a page not published from the vault.
