---
name: capture
description: "Captures a thought, link, pasted text, or file into the vault inbox as a new note with correct frontmatter from the start (title, type, status, created, updated, tags, source). Use when the user says 'capture this', 'put this in my inbox', 'note this down for later', 'save this link', pastes material to keep, or runs /asb-core:capture. Does not decide where the note belongs; that is /asb-core:triage."
argument-hint: "<text, URL, or file path>"
---

# Capture: into the inbox

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
On exit 2, stop and show the message. Use the folder, field and value names from the JSON.

## Steps

1. **Material.** Take the argument or what the user pasted. Nothing given: ask for it.
   - A file path: keep the file where it is if it is already in the vault; otherwise suggest moving it to `<inbox>/capture/` and link to it.
   - A URL: store it in `source`. Do not fetch pages that need a login.
2. **Title.** A short, specific title (what it is about, not "Note" or "Link"). The file name is the title in kebab-case or with spaces, as the vault already does; look at two existing notes to match.
3. **Frontmatter**, with the configured names:
   - `title`, `created` and `updated` (today), `tags: [inbox]`;
   - `type`: your best guess from the configured list; `status`: the configured value for `idea`;
   - `source` when there is one.
4. **Body.** The material, cleaned up but not rewritten: keep the user's words. Add one line on why it was captured if the user said so.
5. **Write** the note in the inbox folder. Capture is low-risk: write directly, no pause, unless the content is long or sensitive (then show it first).

Wrap up: one line with the note name, and suggest `/asb-core:triage` when the inbox holds more than a few notes.
