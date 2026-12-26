# ART second brain

A modular Obsidian second brain for **SAFe Product Owners and System Architects**, delivered as plugins for **Claude Code and GitHub Copilot**.

Start with nothing but a clean vault structure. Add a role, a journal, meeting processing, time tracking, connectors to your backlog and wiki tools, or an always-on server **only when you want them**. Every integration also works by hand: no connector is ever required.

New to the suite? Follow the [how-to guide](docs/how-to.md), from installing to a normal week, in either assistant.

## Install

The suite runs in **Claude Code** and in **GitHub Copilot**, from the same source. Pick yours. Always start with `asb-core`, then add your role and only the modules you want:

`asb-core`, `asb-role-architect`, `asb-role-po`, `asb-journal`, `asb-meetings`, `asb-time` (needs `asb-journal`), `asb-pi-cadence`, `asb-ledger`, `asb-connector-calendar`, `asb-connector-confluence`, `asb-connector-ado`, `asb-rhythm` (needs `asb-journal`)

### Claude Code

In a terminal, inside your vault folder:

```sh
claude plugin marketplace add makehay-be/art-second-brain
claude plugin install asb-core@art-second-brain --scope local
claude plugin install asb-role-po@art-second-brain --scope local   # and so on, one line per plugin
```

`--scope local` keeps the skills active in this vault only. The role plugins depend on `asb-core` and install it automatically.

### GitHub Copilot

**In VS Code**, clone the repository, run *Install Plugin from Source* from the command palette and choose a folder under `plugins/`, one per plugin. In the chat, choose **Copilot** (not Local) and **Interactive**. VS Code keeps its own copy of a plugin, so after an update you install it again.

**In Copilot CLI:**

```sh
copilot plugin marketplace add makehay-be/art-second-brain
copilot plugin install asb-core@art-second-brain
copilot plugin install asb-role-po@art-second-brain   # and so on, one line per plugin
```

Copilot does not install dependencies: install `asb-core` yourself, it holds the guard on the Obsidian CLI. VS Code also shows the plugins installed with Copilot CLI, and can add this repository as a plugin marketplace itself (setting `chat.plugins.marketplaces`, experimental, not tried).

### Set up

Then, in a chat of your assistant with your vault folder open:

```
/asb-core:setup
/asb-role-architect:setup     # if you hold that role
/asb-role-po:setup            # if you hold that role
/asb-journal:setup            # if you want daily and weekly notes
/asb-meetings:setup           # if you want to process meeting notes
/asb-time:setup               # if you want to book time, after the journal
/asb-pi-cadence:setup         # if you want PIs and iterations on a calendar
/asb-ledger:setup             # if you report time per cost account
/asb-connector-calendar:setup # if you want your meetings from the calendar
/asb-connector-confluence:setup  # if your wiki is Confluence
/asb-connector-ado:setup      # if your backlog lives in Azure DevOps
```

`asb-rhythm` needs no setup: it follows the modules you switched on.

Other commands: Claude Code takes the full name (`/asb-journal:daily`). In Copilot a skill with a unique name is just `/daily`; `setup` and `fetch` keep the plugin name.

### What was tried where

| Tool | State |
|---|---|
| Claude Code | supported; tried on macOS, automated tests on Linux |
| VS Code (agent mode) | Copilot harness tried on macOS with the core and journal plugins, and the calendar and backlog guards (stand-ins); the other modules not yet |
| Copilot CLI | install, skill loading and the guards are checked automatically; no trial run with a real model yet |
| Windows, other editors, Copilot cloud agent | not tried |

No connector has been tried against a real service yet, in either assistant.

A guard makes the assistant ask before a connector writes. In Copilot's Autopilot, or with permissions that approve by themselves, nobody would be asked, so the connector guards refuse every write there; reading still works. Set the chat to Interactive with manual permissions to write. The guards read the mode from Copilot's session log, which is not a documented interface. VS Code's deprecated Local harness keeps no such log and was not tried: use the Copilot harness. A company setting that allows only managed hooks (`allowManagedHooksOnly`) switches the guards off in VS Code unless an administrator enables the plugin.

## What you get

| Plugin | Status | Gives you |
|---|---|---|
| `asb-core` | available | PARA folders with hub notes, Home, Conventions, ten note templates, `Kit-Config.md`. Skills: `setup`, `capture`, `triage`, `new-note`. A guard hook blocks Obsidian CLI calls that would hit the wrong note. Needs **no** Obsidian community plugin. |
| `asb-role-architect` | available | Architect area branch, ADR and NFR catalogue folders, a note that explains RCDA, ADR/NFR/enabler templates. Skills: `setup`, `adr`, `nfr`, `rcda`. |
| `asb-role-po` | available | Product Owner area branch, ART-working folder, PI objective and backlog snapshot templates. Skills: `setup`, `backlog-note`, `pi-objectives`. |
| `asb-journal` | available | Daily and weekly notes, seven markers (action, candidate, waiting-for, decision, question, risk, fact with subtypes) and open-point codes. Skills: `setup`, `daily`, `weekly`, `sweep`. |
| `asb-meetings` | available | Turns pasted notes, a dropped transcript (text, Markdown, VTT, SRT, PDF) or a meeting from your own note tool (read-only) into a summary, decisions, actions, questions and risks. Skills: `setup`, `process`. |
| `asb-time` | available | Time bookings in the daily note on projects and areas, day totals, planned versus actual, pictures of a day and a week, and an export block for a timesheet tool. Skills: `setup`, `book`, `report`, `show`. |
| `asb-pi-cadence` | available | The calendar of Program Increments and iterations: one note per PI, where the train is today, and time reports per PI or iteration. Skills: `setup`, `new-pi`, `status`. |
| `asb-ledger` | available | A tree of numbered accounts over the projects and areas, an account per booking, and guardrails in the time report. Skills: `setup`, `assign`, `overview`. |
| `asb-connector-calendar` | available | The meetings of a day from an `.ics` file or a calendar connector into the daily note, free slots, and focus blocks after consent. Skills: `setup`, `day`, `focus`. |
| `asb-connector-confluence` | available | A Confluence page as input for a note: pasted, exported, or read through your own connector. Publishes a note as a page after your yes, updates only pages it published, and can put the previous text back. Not yet tried against the real service. Skills: `setup`, `fetch`, `publish`. |
| `asb-connector-ado` | available | Backlog items, iterations and capacity from Azure DevOps: pasted, exported as CSV, or read through your own connector. Creates a work item or adds a comment after your yes, and a guard makes the assistant ask before any write tool of the server (in Copilot's Autopilot it refuses). Not yet tried against the real service. Skills: `setup`, `fetch`, `post`. |
| `asb-rhythm` | available | A day and week rhythm that runs the skills of the modules you switched on in a fixed order. Skills: `day-start`, `day-close`, `week-start`, `week-close`. |
| `server` | planned | See [docs/modules.md](docs/modules.md). |

With both roles, a **Shared** area appears for work that serves both, and for the tension between them.

## Design

### Modules

Every module depends on `asb-core` and nothing else, except `asb-time` and `asb-rhythm`, which also need `asb-journal`. The minimal vault is `asb-core` alone: no journal, no ledger, no time tracking, no connector, no server.

<!-- archimate-kit: module-graph -->
![ART second brain: module graph](docs/img/module-graph.svg)
<!-- layout: 1195x841 · 4/14 straight lines · 0 crossings · 0 lines through boxes · 0 overlapping box pairs · 0 route overrides · nesting: 13 standard, 0 tolerated, 0 deviation, 0 open -->

> Notation: ArchiMate 3.2. Icon legend: [ArchiMate 3.2 Reference Cards (The Open Group, free PDF)](https://www.opengroup.org/sites/default/files/docs/downloads/n221p.pdf). Green = off-the-shelf software; blue = what this repository builds.
<!-- /archimate-kit: module-graph -->

Planned modules and what they add: [docs/modules.md](docs/modules.md). `asb-meetings` works with or without the journal (without it, each meeting becomes its own note); `asb-ledger` and `asb-time` are independent of each other, and together give time per account; `server` is the only module that needs an always-on machine.

### What happens when you run a skill

Every skill starts with **Stage 0**: `kit_contract.py` reads `Kit-Config.md` and either returns the configuration or stops with a `ContractError` that names the fix. Only then does the skill read or write notes. `scaffold.py` creates missing files and never overwrites one. A hook screens every Obsidian CLI call, because the CLI silently falls back to the open note when it gets an argument it does not understand.

<!-- archimate-kit: skill-runtime -->
![ART second brain: what happens when you run a skill](docs/img/skill-runtime.svg)
<!-- layout: 1665x465 · 5/9 straight lines · 0 crossings · 0 lines through boxes · 0 overlapping box pairs · 0 route overrides · nesting: 4 standard, 0 tolerated, 4 deviation, 0 open -->

> Notation: ArchiMate 3.2. Icon legend: [ArchiMate 3.2 Reference Cards (The Open Group, free PDF)](https://www.opengroup.org/sites/default/files/docs/downloads/n221p.pdf). Green = off-the-shelf software; blue = what this repository builds.
<!-- /archimate-kit: skill-runtime -->

A skill proposes first and writes after your consent, in one question round. The exceptions only record what you just gave: `capture` (unless the content is long or sensitive), a line added with `daily`, and `new-note` for a note that is not a project or area.

### Integration levels

Every integration climbs the same ladder. A skill reads the configured level and steps down, with a one-line notice, when that level is not reachable. Level 0 always works.

![Integration levels: the same ladder for every integration](docs/img/integration-levels.svg)

### Which configuration wins

`Kit-Config.md` holds a ```` ```kit-config ```` JSON block with your roles, modules, levels, folder names, journal marker letters, and the **names of the common frontmatter fields** (`title`, `type`, `status`, `role`, `created`, `updated`, `review`, `up`, `related`, `source`, `tags`) and of the `type`, `status` and `role` values. Fields that only one module uses, such as `decided` or `business_value`, have fixed names. Skills read it at runtime and stop with a clear error when it is invalid. An existing vault maps its own names instead of renaming anything. Templates are copied once; edit them freely.

![Which configuration wins](docs/img/config-precedence.svg)

*The two ArchiMate views are generated with the [archimate-kit](https://github.com/makehay-be/archimate-kit) plugin from `docs/img/*.json` (command in each spec's `_provenance` key, house rules in `.archimate-kit/house-rules.md`); the other two by `scripts/diagrams.py`. Never edit an SVG by hand.*

## A day and week rhythm

The modules are building blocks, and `asb-rhythm` is an optional order to use them in, next to the PI and iteration cadence that SAFe already gives.

| Skill | Steps, each only when its module is on |
|---|---|
| `day-start` | Daily note and due actions, meetings and free slots, a focus block, place in the PI |
| `day-close` | Meetings not yet processed, book the time, sweep today's markers |
| `week-start` | Last week's focus points, what is due, place in the PI, planned time. Reads only |
| `week-close` | Sweep, weekly note, planned versus actual, picture of the week |

- A step appears only when its module is on. With the journal alone, a day start is short.
- A step can be skipped, and writes the same way its module does on its own.
- It runs when you ask for it. The planned `server` module could later prepare it at set hours.

## Requirements

- Claude Code with plugin support, or GitHub Copilot in VS Code or the CLI (see [what was tried](#what-was-tried-where)).
- Python 3.10+ (standard library only).
- Obsidian. Optional: Dataview (live lists in hub notes), Templater, the Obsidian CLI (moves that update backlinks). Recommended: [Folder Notes](https://github.com/LostPaul/obsidian-folder-notes), so a click on a folder opens its hub note.

## Development

See [MAINTENANCE.md](MAINTENANCE.md). Short version: edit shared code in `shared/`, run `python3 scripts/build.py`, run `python3 scripts/check.py`. The hooks (`git config core.hooksPath .githooks`) block private or non-English content at commit and run every check at push.

## License

Copyright (C) 2026 Make Hay BV. [GPL-3.0-or-later](LICENSE). The notes, templates and folders that the plugins put in your vault are yours to use under any terms: see [NOTICE.md](NOTICE.md).

SAFe® and Scaled Agile Framework® are registered trademarks of Scaled Agile, Inc. RCDA (risk- and cost-driven architecture) was developed at CGI. This project is not affiliated with or endorsed by either.
