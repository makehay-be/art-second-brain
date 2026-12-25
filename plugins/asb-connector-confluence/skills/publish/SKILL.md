---
name: publish
description: "Use for every request to write to Confluence or the wiki, before calling any wiki tool: publish a note as a page, update, edit or add a line to a page, comment on it, move or delete it, or put the previous text back. Only publishes notes and updates pages published from this vault, after a preview and your yes; refuses other pages. Triggers: 'publish this to Confluence', 'put this ADR on the wiki', 'update the Confluence page', 'add a line to the wiki page', 'werk de Confluence-pagina bij', 'revert the wiki page', /asb-connector-confluence:publish."
argument-hint: "[note] | revert [note]"
---

# Publish a note

Vault root: `${CLAUDE_PROJECT_DIR}`. Below, `publish.py` is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/publish.py … --vault ${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and the session folder for the second, here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` and `${CLAUDE_PLUGIN_ROOT}/references/writes.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --module connector-confluence --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message; `/asb-connector-confluence:setup` adds the module.
Site, space and parent page: `<meta>/Wiki-connection.md`.

## What it does, and nothing else

Create a new page from one note, or replace the text and title of a page in the register (`publish.py status --page <id>` or `--note "<note>"`; it needs one of the two). Any other page: say that this skill does not change it and that the user does it in the wiki. Never delete, move, archive, comment, label or change permissions.

## Step 1: prepare

`publish.py prepare "<note>"` gives the title and the text that may leave the vault, and what was taken out. Send that text, not the note, and never leave out or reword a sentence of it on your own. Then `publish.py status --note "<note>"`: a row means update, `null` means new page.

Read the text before you show it. Point out sensitive remarks about people (health, absence, performance), names that do not belong on a shared page, and sentences that only make sense inside the vault. Propose the change; do not make it silently, and do not put it in the preview: the preview holds one text, the one a yes publishes.

For an update with a connector, read the page now and compare its version with the register. Newer in the wiki: say that the update would replace a change someone made there.

## Step 2: preview, then pause

Show, in the message itself: new page or update (with address), space and parent, the title, the full text in a code block, and what was taken out. Ask for a yes for this one write. A yes means exactly the text shown; a proposed change is an option beside it, never what a plain yes publishes. A change to the text, however small, means a new preview and a new yes.

**Level below 3, or no write tool in the session:** give the same title and text to paste into the wiki, say in one line why, and write nothing anywhere.

## Step 3: write once

For an update, first keep the current text: read the page as Markdown and pass it unchanged on stdin, with a quoted heredoc, to `publish.py save --page <id> --version <n>`. Saving failed: do not update.

Then create or update with the server's tool (`createConfluenceContent` / `updateConfluenceContent`, `createConfluencePage` / `updateConfluencePage`, or `confluence_create_page` / `confluence_update_page`), as Markdown. The guard of this plugin asks once more before the tool runs; where GitHub Copilot would answer that question by itself, it refuses the write. When the call fails or the answer is unclear, do not repeat it: search by title or read the page and report what you find.

## Step 4: register and log

After a write that succeeded:
1. `publish.py record --page <id> --version <n> --title "<title>" --space "<space>" --note "<note>" --url "<address>"`, with the version the server reports.
2. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/write_log.py --system confluence --action "<created | updated> page <id> \"<title>\" in <space>" --vault ${CLAUDE_PROJECT_DIR}`

In both commands, remove quotes, backticks and `$` from titles, so the shell cannot read them as a command.

## Revert

`publish.py status --note "<note>"` lists the saved texts of the page, the last one highest. Read it, read the page, and preview: this replaces the current text with the saved one; name a newer change in the wiki if there is one. After a yes, follow steps 3 and 4 (the current text is saved first). Without saved text, or for a page that was new: say that the wiki's own page history or delete is the way.

Wrap up: the address, the version, and that the register and the log have the change.
