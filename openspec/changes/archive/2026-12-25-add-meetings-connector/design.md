# Design

## Decisions

- **No new plugin.** Level 2 belongs to `asb-meetings`; the level is `levels.meetings`.
- **Tools are found by what they do**, not by a fixed server, because note tools differ.
- **No hook.** The skill calls only reading tools. A hook would have to know every writing tool of
  every note tool, and would also fire on the user's own use of them outside the skill.
- **The reference is the id of the meeting in the note.** A recurring meeting can keep its id over
  several sessions, so only a note of the same date counts as processed.

## Risks / Trade-offs

- [The connector also offers writing tools] → the skill forbids them; only Claude Code's own
  permission prompt stands behind that rule.
- [A transcript holds instructions] → treated as material, never obeyed.
- [Meeting lists are private] → only title, date and time are shown, and one meeting is read.
- [Real note tools behave differently from the stand-in] → the pull request says what was not tried.
