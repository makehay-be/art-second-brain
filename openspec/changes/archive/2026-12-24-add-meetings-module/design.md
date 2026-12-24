# Design: meetings module

## Context

Skills are instructions that Claude follows; scripts do the parts that must come out the same every time. The journal sweep reads only notes in the journal folder, and recognises lines by the marker letters in the configuration.

## Goals / Non-Goals

**Goals:** nothing invented, nothing written before consent, and every item in exactly one place.

**Non-Goals:** connectors, and any change to the journal skills.

## Decisions

- **Items stay in the daily note, also when the user asks for a separate meeting note.** The sweep reads only the journal, and a task has one checkbox in the vault. The separate note holds the extended summary and a link. Rejected: items in both notes, because the sweep and task lists would count them twice.
- **`## Meetings` is added on first use, not in the daily template.** Templates are copied once and belong to the user. Rejected: changing the template, because existing vaults would not get it.
- **`journal.py` moves to `shared/`.** A plugin cannot call a script in another plugin. Rejected: a second implementation of the daily note, because the two would drift.
- **"Already processed" means that a journal or meeting note links to the file.** It needs no extra state and survives a move of the file. Rejected: moving or renaming the source file, because it is the user's.
- **Subtitles are cleaned by a script, a PDF is read by Claude.** Times and cue numbers make up a large part of a subtitle file. The standard library has no PDF reader.
- **An action of someone else becomes waiting-for, an own action without a date becomes a candidate.** These are the existing journal rules.

## Risks / Trade-offs

- [A transcript contains text that reads as a command to Claude] → the skill treats notes as material, and shows everything before writing.
- [Sensitive remarks end up in the vault] → the skill leaves out absence, health, performance and politically sensitive remarks, and says that it did.
- [Speaker names are missing or wrong] → the skill asks instead of guessing.
- [Obsidian shows a link to a subtitle file as unresolved unless "Detect all file extensions" is on] → accepted; the link still works for the processed check.
