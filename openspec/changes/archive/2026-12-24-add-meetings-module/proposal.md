# Add the meetings module

## Why

Decisions and actions from meetings get lost in transcripts and loose minutes. The journal module already has markers and a sweep that bring such items to their home, but the user has to type every line. The meetings module turns the notes of one meeting into those lines.

## What Changes

- New optional plugin `asb-meetings` with two skills: `setup` and `process`.
- Input: text pasted in the chat, or a file dropped in the inbox capture folder (text, Markdown, VTT, SRT or PDF). These are integration levels 0 and 1.
- Output: a short summary, decisions, actions, open questions and risks, shown first and written after consent.
- With the journal on, everything goes under the meeting's own heading in the daily note of the meeting date. With the journal off, each meeting is one note in resources.
- New note type `meeting`, required only while the module is on.
- `journal.py` becomes a shared script, so both plugins create daily notes the same way.

### Out of scope

- A meeting-notes connector (level 2) and automatic processing (level 4).
- Reading the calendar, creating person notes, and minutes to send to others.
- Word documents and audio.

## Capabilities

### New Capabilities

- `meetings`: processing the notes of one meeting into the vault.

### Modified Capabilities

None.

## Impact

- New: `plugins/asb-meetings/`.
- Changed: `shared/scripts/`, and with it a patch version of every plugin; the conventions note of `asb-core`.
- Existing vaults: no change until the module is set up. A configuration written before this module stays valid.
