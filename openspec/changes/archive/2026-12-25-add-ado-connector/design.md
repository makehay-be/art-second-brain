# Design: Azure DevOps connector

## Context

Azure DevOps has a hosted MCP server and a local one, with mostly the same tool names. The user
decides which one Claude uses and how it signs in. No test organisation is available.

## Goals / Non-Goals

**Goals:** nothing is written to the backlog tool without a yes, and the export route works without any account.

**Non-Goals:** managing the board, and supporting other backlog tools.

## Decisions

- **The connector is found by its tool names, not by a server name.** The user names a server freely.
  The skills look for the work item and iteration tools in the session.
- **A CSV export is read by a script** (standard library). It maps the usual column names, strips the
  HTML of long fields, and reports the columns it did not find, so that nothing is guessed.
- **Names of people stay out of the fetched items.** The snapshot does not need them.
- **The hook asks, it does not block.** It covers every write tool of the server, also those the
  skills never use, because Claude can call them outside a skill. Rejected: blocking, because the
  user may have good reasons to change an item by hand.
- **Only two writes: create and comment.** A new item cannot damage an existing one. Rejected: adding
  a child item, because it changes the parent.
- **Recommend the server's read-only mode at level 2.** It protects also when a rule is not followed.

## Risks / Trade-offs

- [Not tried against the real service] → tried against a stand-in with invented data; the pull request says so.
- [Tool names change or differ] → skills describe the action; the hook only knows the known names, and setup says so.
- [Text in a work item contains instructions] → treated as material, never obeyed.
- [The same item is created twice after an unclear error] → the skill searches by title before retrying and never retries on its own.
