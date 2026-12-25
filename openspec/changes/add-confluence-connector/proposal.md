# Add the Confluence connector

## Why

Design pages, decisions and meeting notes often live in a wiki. The user wants a page as input for a
note, and sometimes a note has to end up in the wiki.

## What Changes

- New optional plugin `asb-connector-confluence` with three skills: `setup`, `fetch` and `publish`.
- Read: a page, pasted (level 0), from an HTML, Word or PDF export in the inbox capture folder
  (level 1) or through the connector the user set up in Claude (level 2).
- Write (level 3): publish a note as a new page, or update a page this plugin published itself.
  Always after a preview and a yes for that one write, with a line in the write log. The text an
  update replaces is saved in the vault first, so it can be put back.
- The plugin ships no server and asks for no token.

### Out of scope

- Updating, moving, archiving or deleting a page the skills did not publish.
- Comments, labels, attachments, images, permissions and public links.
- Keeping a note and a page in step automatically.
- Level 4 (pushed input): belongs to `server`.

## Capabilities

### New Capabilities

- `connector-confluence`: reading a wiki page, and publishing a note with one narrow guarded write.

## Impact

- New: `plugins/asb-connector-confluence/`.
- Changed: `kit_contract.py`, the marketplace file, docs. The write rule and the write log in
  `shared/` are those of the connectors.
- Existing vaults: no change until the module is set up.
