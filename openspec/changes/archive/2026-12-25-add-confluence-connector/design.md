# Design: Confluence connector

## Context

The official Atlassian MCP server covers Confluence Cloud only. Its tool names changed between
versions (`getConfluencePage`, later `getConfluenceContent`), and its second version also reaches
some tools through general `executeWrite` and `executeDestructive` tools. Servers for other hosting
use their own names. No test site is available.

## Goals / Non-Goals

**Goals:** nothing is written to the wiki without a yes, a page the plugin did not publish is never
changed by the skills, and the export route works without any account.

**Non-Goals:** synchronisation, and a faithful copy of macros, images or layout.

## Decisions

- **The connector is found by its tool names, not by a server name.** The skills describe the action
  and name the known tools as examples.
- **A register in the meta folder says which pages the plugin published**, with their version. It is a
  plain table, so the user can see and correct it. Rejected: a marker on the page itself, because
  anyone can copy it.
- **A newer version in the wiki than in the register is reported before an update**, because the
  update would replace what someone else wrote.
- **Publishing goes through a script** that takes out what belongs to the vault: properties, private
  comments, inline fields, embeds, queries, block ids and journal tags. Links between notes become
  plain text. The preview names what was taken out.
- **Exports are read by a script** (standard library): HTML, and the Word export, which is a web
  archive. A PDF is read by Claude itself.
- **The hook asks before every write tool**, also those the skills never use, **and refuses** a
  Confluence tool aimed at a page that is not in the register. The trial run showed that a request
  in plain words can skip the skill, and a plain yes then overwrote a page without a saved copy.
  Rejected: only asking. The general write tools are asked about, not refused, because they also
  serve other products.
- **Revert** writes back the saved text, as a normal guarded update. A new page is removed by the
  user in the wiki.

## Risks / Trade-offs

- [Not tried against the real service] → tried against a stand-in with invented data; the pull request says so.
- [Tool names change or differ] → the hook only knows names with "confluence" and the two general write tools, and setup says so.
- [An update loses macros added in the wiki] → updates only on published pages, with a warning when the version moved.
- [Text on a page contains instructions] → treated as material, never obeyed.
- [A page is created twice after an unclear error] → the skill searches by title before retrying and never retries on its own.
