# Shared workflow of the ART second brain skills

> **When:** on every skill call of every plugin in this suite, before the skill's own steps. Each `SKILL.md` points here instead of repeating these rules.

The plugins are **vault-agnostic**. Your vault's own rules live in the vault. On conflict, the vault wins, in this order: the vault's `CLAUDE.md`, then `Kit-Config.md`, then `Conventions.md`, then this file.

## Stage 0 — vault, configuration and environment

1. **Vault root** = the project folder of the session. The `SKILL.md` passes it as an absolute path.
2. **Read the configuration.** Run the `kit_contract.py check` command given in the `SKILL.md`.
   - Exit code 2 = `ContractError`. **Stop**, show the message, and point to the fix it names (usually `/asb-core:setup` or a role/module setup skill). Never guess a fallback.
   - On success you get JSON with `roles`, `modules`, `levels`, `folders`, `fields`, `values`, `obsidian`. Use **these** names for folders, frontmatter fields and values, never the defaults in this file.
3. **Obsidian CLI.** If `obsidian.cli` is `true` in the configuration and `command -v obsidian` succeeds, prefer the CLI for structural operations (see below). Otherwise use the file tools.
4. **Modules that are off stay invisible.** Never create, link to or mention notes, fields or folders of a module that is disabled in the configuration (for example: no daily-note link when `journal` is off, no ledger field when `ledger` is off).

## Integration levels

Every integration (meetings, Azure DevOps, Confluence, calendar) has a level in the configuration:

| Level | Meaning | What the skill does |
|---|---|---|
| 0 | manual | Asks the user to paste the content into the chat. |
| 1 | file-drop | Reads exports the user placed in the inbox capture folder. |
| 2 | connector, read-only | Reads via an MCP server or script. |
| 3 | connector, write | May write, behind a guard, with explicit consent per write. |
| 4 | server push | A watcher or webhook delivers input; needs the `server` module. |

If the configured connector is not reachable, **step down one level, say so in one line, and continue**. Never fail silently, never fail hard on a missing connector.

## Write rules

- **Body of an existing note → `Edit`.** Surgical, section by section. Never rewrite a whole note.
- **New note, move, rename, delete:**
  - with the Obsidian CLI: `obsidian create`, `obsidian move`, `obsidian rename` (they update backlinks). Arguments are `key=value` only; always pass `file=` or `path=`. Never pass flags such as `--help`: the CLI ignores them and falls back to the active note. Never use `permanent` on delete.
  - without the CLI: `Write` for a new note. For move or rename, warn that backlinks will not be updated and list the notes that link to the old name (search for `[[old-name`).
- **Frontmatter:** use only the fields in `Conventions.md`, under the names in the configuration. Set `updated` to today on every content change.
- **Values:** use exactly the configured values. A near-miss (`actief` next to `active`) silently breaks queries.
- **Never write to external systems** unless the integration level is 3 and the user consented to that specific write.

## The mandatory pause

- **Write nothing before the pause.** Report first, in one overview: what you found, what you propose, where it goes.
- Put the decisions the user must take in **one question round**: at most four questions, recommended option first and marked.
- Do not ask again what the user already answered in the conversation.
- **Ask in plain text, not with a question tool** (such as `AskUserQuestion`). Put the full proposal and the question in the same message and end your turn there. Text written before a tool call can reach the user as a short summary only, so they would be asked to agree to something they have not seen.
- Until the user answered, nothing is written: do not report it as done or filed.
- **Exceptions**, each stated in its `SKILL.md`: a skill that only reads has no pause, and a skill that only records what the user just gave (a captured item, a line in the daily note, a single new note that does not change the structure of the vault) writes directly and says what it wrote.

## Wrap-up (every skill)

1. **Short report** in 2–4 lines: what changed and where.
2. **Next step:** the skill that logically follows, with its argument.
