# ART second brain

A modular Obsidian second brain for SAFe Product Owners and System Architects, shipped as a Claude Code plugin marketplace.

## Ground rules

- Everything in the repository is generic and in English: no employer, person or internal tool names. `scripts/lint-leaks.py` enforces this; the names it blocks are in a private file (see [MAINTENANCE.md](MAINTENANCE.md)).
- Enable the hooks once per clone: `git config core.hooksPath .githooks`.
- Edit shared code and references in `shared/` only, then run `python3 scripts/build.py`.
- Before pushing: `python3 scripts/check.py` runs every check. The pre-push hook and CI run the same script.
- A new module starts with an OpenSpec change in `openspec/changes/`, agreed before building. Small fixes need none.
- How to release, redraw the diagrams and add a module: [MAINTENANCE.md](MAINTENANCE.md).
- Journal markers are configurable: read them from `markers` in the configuration, never hard-code a letter.

## Status

- Available: `asb-core`, `asb-role-architect`, `asb-role-po`, `asb-journal`, `asb-meetings`, `asb-time`, `asb-pi-cadence`, `asb-ledger`, `asb-connector-ado` (tried against a local stand-in only).
- Planned, in this order: the connectors, then `server`. See [docs/modules.md](docs/modules.md).
- All skills have been tried in a real session, meetings with the journal off included; `asb-pi-cadence`, the PI period of `asb-time` and `asb-ledger` not in Obsidian yet; `asb-connector-ado` against a stand-in only.
- A change in `openspec/changes/` stays open until the module has been tried in a session.
