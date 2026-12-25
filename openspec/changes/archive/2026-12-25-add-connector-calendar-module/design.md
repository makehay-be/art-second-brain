# Design: calendar connector

## Decisions

- **One script reads both sources.** The skill writes what a connector returned as JSON, so free
  slots and headings are worked out the same way as from a file.
- **The script writes the headings,** as `### HH:MM Title`, the form `asb-meetings` uses. It adds
  only what is not there, so running it twice changes nothing.
- **Private events are left out of the note** unless the user names them.
- **Settings in a note** (`Calendar-settings` in the meta folder): working day, shortest free slot
  and time zone. Rejected: new keys in the configuration, which every plugin would need to know.
- **The hook asks for every tool it does not know to be reading**, on servers with "calendar" in
  their name. Rejected: a list of write tools, which a new server would slip past.

## Risks / Trade-offs

- [`.ics` recurrence is wide] → common rules are expanded; any other is reported by title.
- [Exports use their own time zone names] → IANA and common Windows names; an unknown one is reported.
- [A server without "calendar" in its name is not caught by the hook] → setup says so.
- [No real calendar account in the trial] → the pull request says which levels were not tried.
