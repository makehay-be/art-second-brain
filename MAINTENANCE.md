# Maintenance

## Twins

Some files exist in more than one place. The source is always in `shared/`; `scripts/build.py` copies it, and `build.py --check` (pre-commit and CI) fails when a copy drifts.

| Source | Copies |
|---|---|
| `shared/scripts/kit_contract.py` | `plugins/*/scripts/kit_contract.py` |
| `shared/scripts/scaffold.py` | `plugins/*/scripts/scaffold.py` |
| `shared/scripts/journal.py` | `plugins/*/scripts/journal.py` (used by `asb-journal`, `asb-meetings` and `asb-time`) |
| `shared/scripts/pi_calendar.py` | `plugins/*/scripts/pi_calendar.py` (used by `asb-pi-cadence`, `asb-time` and `asb-role-po`) |
| `shared/scripts/ledger.py`, `targets.py` | `plugins/*/scripts/` (used by `asb-ledger` and `asb-time`) |
| `shared/scripts/write_log.py` | `plugins/*/scripts/write_log.py` (used by the connectors) |
| `shared/references/workflow.md` | `plugins/*/references/workflow.md` |
| `shared/references/writes.md` | `plugins/*/references/writes.md` (used by the connectors) |
| `plugins/asb-role-architect/assets/vault-both-roles/` | `plugins/asb-role-po/assets/vault-both-roles/` (identical by hand; scaffold keeps whichever lands first) |

## Leak gate

`scripts/lint-leaks.py` blocks private names, home folders and lines that look Dutch. Enable it once per clone:

```sh
git config core.hooksPath .githooks
```

The names to block (organisations, people, internal tools) would leak if they were in the repository, so they live in a private file: `$LEAK_PATTERNS`, or else `~/.config/art-second-brain/leak-patterns.txt`. One regular expression per line, matched without case. Without the file, as in CI and in a contributor's clone, only the home folder and language checks run, and the output says so.

## Checks

`python3 scripts/check.py` runs lint-leaks, the twin check, the unit tests, the OpenSpec validation, the plugin validation and `scripts/copilot-check.py` (install, skills and guards in GitHub Copilot CLI, with a scripted model; needs `npm install -g @github/copilot`). It runs in two places:

- **pre-push hook**: before every push, on your own machine. It works when CI does not, but only in a clone where the hooks are enabled. A check whose tool (`claude`, `openspec`) is not installed is skipped and reported.
- **CI**: once per change to a pull request and once per push to `main`. There a missing tool is a failure. The tool versions are pinned in `.github/workflows/ci.yml`.

The pre-commit hook runs only the two fast checks, lint-leaks and twins.

## Diagrams

- **ArchiMate views** (`docs/img/module-graph`, `docs/img/skill-runtime`): edit the JSON spec, then run the [archimate-kit](https://github.com/makehay-be/archimate-kit) plugin (`/archimate-kit:view`, script mode `--view`, Python 3.11 or newer) from `docs/img/`. The repository overlay `.archimate-kit/house-rules.md` supplies the extra nesting rules. Update the README block between the `archimate-kit` markers by hand (image, layout comment with the metrics line, English legend).
- **How-to guide** (`docs/how-to.md`): its views are `docs/img/howto-*.json`, drawn the same way. The two sample pictures (`howto-sample-*.svg`) are output of `bookings.py draw` on a vault with invented data. Change the guide when a skill, command or level changes.
- **Plain diagrams** (`integration-levels`, `config-precedence`): `python3 scripts/diagrams.py`.
- When a module becomes available, move it in `module-graph.json` from the *Planned* to the *Available* grouping.

## Try a change before merging it

The marketplace serves `main`, so test a branch from a clone of your own: check out the branch, then start Claude Code in the test vault with `claude --plugin-dir <clone>/plugins/<name>` (repeat the flag for more plugins). For that session it replaces the installed plugin of the same name.

## Trial run

`python3 scripts/trial.py` runs the skills headless in freshly built test vaults and checks the files: at every consent question nothing may have changed, and after the yes the expected notes and links must be there. Run it on a branch before opening its pull request, then look at the notes in Obsidian and read the answers for wording; neither is checked.

It needs a signed-in `claude` command and uses your Claude usage, so it is not part of `check.py` or CI. `-k <text>` picks scenarios, `--dry-run` only builds the vaults, `--plugins <dir>` tests another clone. Vaults, one transcript per prompt and `report.md` end up in the folder the script names. The sessions may run `python3` without asking. Started from inside a Remote Control session, add `--permission-mode auto`.

A scenario with a connector runs against a stand-in server from `tests/standin/`. Where it sets `approve`, `approver_server.py` answers the question of a guard in your place, yes for those stand-in tools only, so both the write and the refusal are checked.

A change in behaviour adds or updates a scenario in `tests/trial/scenarios.py`. Model answers vary: run a failed scenario again (`-k`) before treating it as a bug.

## Release

1. Bump the version in the plugin's `plugin.json`, its entry in `.claude-plugin/marketplace.json`, and its `CHANGELOG.md`.
2. `python3 scripts/build.py && python3 scripts/check.py`
3. `claude plugin tag --push plugins/<name>` creates `<name>--v<version>`. Role plugins may then pin `asb-core` with a version range.
4. Users update with `claude plugin marketplace update art-second-brain` and `claude plugin update <name>@art-second-brain`.

## Specs

New modules are specified with [OpenSpec](https://github.com/Fission-AI/OpenSpec); small fixes are not. The files in `openspec/` are plain Markdown. `openspec/config.yaml` holds the rules for them.

- Install the command line tool (Node.js 22.20 or higher): `npm install -g @fission-ai/openspec`. Run `openspec init --tools claude` once per machine to get its skills; they are not part of this repository. It sends anonymous usage statistics unless `OPENSPEC_TELEMETRY=0` is set.
- `openspec/changes/<name>/` holds a change in progress: proposal, design, specs and tasks. `openspec/specs/` holds the agreed behaviour of what is finished; a fix that changes behaviour written there updates the spec in the same pull request.
- After the trial run of a module: `/openspec-archive-change <name>` in a Claude Code session moves its specs to `openspec/specs/`.

## Adding a module

0. `openspec new change add-<module>-module`; write the proposal and specs, run `openspec validate --all --strict`, and get the owner's agreement before building.
1. `plugins/asb-<module>/` with `.claude-plugin/plugin.json` (`"dependencies": ["asb-core"]`), `skills/`, `assets/`.
2. Add it to `.claude-plugin/marketplace.json`; run `scripts/build.py` to get the twins.
3. Add the module name to `AVAILABLE_MODULES` in `shared/scripts/kit_contract.py`, and its setup skill runs `kit_contract.py enable --module <name>`. New `type` values go in `MODULE_VALUES`, never in `LOGICAL_VALUES`: that would break existing configurations.
4. Every skill starts with Stage 0 (`kit_contract.py check --module <name>`), and honours the integration levels in `references/workflow.md`.
5. Add a fixture combination to `tests/test_kit.py`, and scenarios to `tests/trial/scenarios.py`.
