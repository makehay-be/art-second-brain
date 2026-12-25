# Meetings level 2: a meeting from the note tool

## Why

Many users already have the notes and transcript of a meeting in a note tool that Claude can read.
Today they copy or export that text by hand.

## What Changes

- `process` can fetch one meeting through the meeting-notes connector the user has set up in Claude.
- `setup` offers level 2 when the session has such a connector, and tests one read.
- A note records which meeting it came from, so the same meeting is not processed twice.
- Pasted text and files keep working at every level.

The repository owner agreed to this scope on 2026-12-25, as part of the connectors proposal.

## Out of scope

- Writing anything to the note tool.
- A bundled MCP server, sign-in or tokens.
- Level 4, a webhook on a new recording (needs `server`).
- Processing several meetings in one run, or without the user choosing.

## Impact

- Changed: `asb-meetings` (both skills, `meetings.py`), docs.
- Existing vaults: nothing changes until setup is run again and level 2 is chosen.
