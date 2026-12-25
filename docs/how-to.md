# How to use ART second brain

A guide for a Product Owner or System Architect who has never used the suite. You do not need to be a developer: you install a few plugins once, and after that you talk to your assistant.

The suite runs in two assistants: **Claude Code** and **GitHub Copilot in VS Code**. Use the one you have. Where the steps differ, this guide shows both next to each other.

> **Before you use this at work.** What a skill reads from your vault or from a connected tool becomes part of your AI session. Whether you may use this with company data, or connect it to company tools, is up to your organisation's rules. Check those first.

**Contents:** [1 What it is](#1-what-it-is) · [2 Before you start](#2-before-you-start) · [3 Your first vault](#3-your-first-vault) · [4 Choose your modules](#4-choose-your-modules) · [5 A day, a week, a PI](#5-a-day-a-week-a-program-increment) · [6 Role skills](#6-your-role-skills) · [7 Connectors](#7-connectors) · [8 What gets written](#8-what-gets-written-and-when-you-are-asked) · [9 Update, switch off, remove](#9-update-switch-off-remove) · [10 When something fails](#10-when-something-fails)

The diagrams use ArchiMate 3.2. Icon legend: [ArchiMate 3.2 Reference Cards (The Open Group, free PDF)](https://www.opengroup.org/sites/default/files/docs/downloads/n221p.pdf). Green is off-the-shelf software, blue is an application or data, yellow is a person or a step you take. All sample data in this guide is invented.

## 1 What it is

A "second brain" is a set of notes you can rely on: what was decided, what you promised, who you are waiting for. This suite gives such a set of notes a fixed structure and adds *skills*: commands that your assistant carries out on those notes.

- The **vault** is an ordinary folder with Markdown files on your computer.
- **Obsidian** is the app you read and edit them in.
- **Your assistant**, Claude Code or GitHub Copilot, runs the skills.

![The pieces and how they work together](img/howto-big-picture.svg)

Every module is optional except the core, and no connection to any other tool is ever required.

## 2 Before you start

| You need | Claude Code | GitHub Copilot |
|---|---|---|
| Assistant | [Claude Code](https://code.claude.com/docs/en/setup) | VS Code with GitHub Copilot |
| Account | One that can use Claude Code | A Copilot plan |
| Python | 3.10 or newer, available as `python3` | the same |
| Notes app | [Obsidian](https://obsidian.md) | the same |

No community plugin for Obsidian is required; Dataview, Templater and Folder Notes are optional. Using skills counts against your usage.

### What has been tried

| | Tried | Not tried |
|---|---|---|
| Claude Code | On macOS; the automated tests also run on Linux | Windows |
| GitHub Copilot | In VS Code on macOS with one small model: installing from source, the core and journal plugins, and the calendar and backlog write guards | The other modules, most commands as typed in this guide, switching a plugin off, the wiki guard, Copilot CLI with a real model, other editors, the Copilot cloud agent |
| Connectors (both) | With local stand-ins and invented data | **Every real service**: calendar, Azure DevOps, Confluence, meeting-note tools |

## 3 Your first vault

![From nothing to a first vault](img/howto-first-vault.svg)

**Start with an empty, new folder**, not with notes you care about. The setup never overwrites a file, but an empty folder lets you look around freely.

### Install the core and your role

**Claude Code.** In a terminal, inside your new folder. `--scope local` switches the plugins on for that folder only.

```sh
mkdir my-brain && cd my-brain
claude plugin marketplace add makehay-be/art-second-brain
claude plugin install asb-core@art-second-brain --scope local
claude plugin install asb-role-po@art-second-brain --scope local          # Product Owner
claude plugin install asb-role-architect@art-second-brain --scope local   # System Architect
claude
```

**GitHub Copilot.** Get a copy of the repository and make your folder:

```sh
git clone https://github.com/makehay-be/art-second-brain.git
mkdir my-brain
```

In VS Code, open the command palette, run *Install Plugin from Source* and choose `art-second-brain/plugins/asb-core`. Do the same for `asb-role-po` and/or `asb-role-architect`. Always install `asb-core` yourself: Copilot does not add it for you, and it holds the guard that protects your notes. Then open the folder `my-brain` in VS Code and start a chat.

> **Copilot: set the chat first.** At the top of the chat, choose **Copilot**, not **Local**, and use **Interactive** with manual permissions, not **Autopilot**.

### Run the setup

Type these in the chat of your assistant. Run the role setup only for a role you hold.

| Step | Claude Code | GitHub Copilot |
|---|---|---|
| Core | `/asb-core:setup` | `/asb-core:setup` |
| Product Owner | `/asb-role-po:setup` | `/asb-role-po:setup` |
| System Architect | `/asb-role-architect:setup` | `/asb-role-architect:setup` |

The core setup asks four things in one go: your role or roles, the folder names (keep the defaults if unsure), which Obsidian plugins you use, and whether to keep the standard field names. It then lists every file it will create and waits for your answer. Answer in plain words, for example `yes`.

Now open the folder in Obsidian (*Open folder as vault*), then under *Settings → Templates* set the template folder to `90_Meta/Templates`. You get:

```
my-brain/
├── Home.md          your entry point
├── 00_Inbox/        everything new lands here first
├── 10_Projects/     outcomes with an end date
├── 20_Areas/        responsibilities of your role(s)
├── 30_Resources/    reference material
├── 40_Archive/      finished or outdated
├── 50_MOC/          overviews across folders
└── 90_Meta/         conventions, templates, Kit-Config.md
```

The journal module adds `60_Journal/`. `90_Meta/Kit-Config.md` records your roles, modules, folder names and connector levels. Every skill reads it first.

### How you type a command

| | Claude Code | GitHub Copilot |
|---|---|---|
| Most skills | `/asb-journal:daily` | `/daily` |
| Names that several plugins use (`setup`, `fetch`) | `/asb-journal:setup` | `/asb-journal:setup` |

You can also just say what you want ("put this in my inbox"); a command is the sure way to get the right skill. Try the loop once:

| Claude Code | GitHub Copilot |
|---|---|
| `/asb-core:capture Ask the platform team how long a test environment takes to set up` | `/capture Ask the platform team how long a test environment takes to set up` |
| `/asb-core:triage` | `/triage` |

`capture` writes a note in the inbox. `triage` proposes where each inbox note belongs and moves it after your yes.

## 4 Choose your modules

Add one module at a time and use it for a while. For each: install its plugin, then run its setup.

| | Claude Code | GitHub Copilot |
|---|---|---|
| Install | In a terminal inside your vault folder: `claude plugin install <plugin>@art-second-brain --scope local`, then start `claude` again | *Install Plugin from Source* → `plugins/<plugin>`, then start a new chat |
| Set up | `/<plugin>:setup` | `/<plugin>:setup` |

| You want | Plugin | Needs |
|---|---|---|
| Daily and weekly notes, tracking of decisions, actions and risks | `asb-journal` | core |
| Meeting notes turned into decisions and actions | `asb-meetings` | core |
| To book your time and compare it with your plan | `asb-time` | journal |
| Program Increments and iterations on a calendar | `asb-pi-cadence` | core |
| Time per cost account | `asb-ledger` | core |
| Your calendar in the daily note | `asb-connector-calendar` | core |
| Confluence pages in and out | `asb-connector-confluence` | core |
| Azure DevOps backlog in and out | `asb-connector-ado` | core |
| A day and week rhythm over the other modules | `asb-rhythm` | journal |

A sensible order: core and your role, then journal, then meetings or time, then the rest.

![The modules and what each depends on](img/module-graph.svg)

## 5 A day, a week, a Program Increment

### A day

![A day with the calendar, journal, meetings and time modules](img/howto-day.svg)

| When | Claude Code | GitHub Copilot | What happens |
|---|---|---|---|
| Morning | `/asb-journal:daily` | `/daily` | Opens today's note and shows what is overdue, due and waiting. |
| Morning, with the calendar | `/asb-connector-calendar:day` | `/day` | Shows meetings and free slots, puts the meetings with their times in the note after your yes. With time tracking, booked hours are not free. |
| During the day | `/asb-journal:daily we decided to keep the old payment API until PI 2` | `/daily we decided to keep the old payment API until PI 2` | Adds the line with the right marker. |
| After a meeting | `/asb-meetings:process` and your pasted notes | `/process` and your pasted notes | Proposes summary, decisions, actions and risks, and writes them after your yes. |
| End of day | `/asb-time:book payment design from 9:30 to 12` | `/book payment design from 9:30 to 12` | Proposes booking lines and writes them after your yes. A meeting from the calendar already has its times. |
| End of day | `/asb-time:show` | `/show` | Draws the day as a timeline in the note. |

In the daily note, a marker shows what a line is. The default letters are:

```markdown
## Actions

- [ ] #A Send the capacity figures [owner:: me] 📅 2027-01-08

## Meetings

### 10:00 Refinement

Attendees: Sam, Kim

- #D Split the checkout story; a single large story was rejected
- #W Test data from the platform team [owner:: Sam]
- #R The payment provider sandbox is unstable

## Time

- 09:00-09:30 Daily stand-up [for:: [[Overhead]]]
- 09:30-12:00 Payment flow design [for:: [[PRJ-Webshop-checkout]]]
```

`#A` action, `#C` candidate (no date yet), `#W` waiting for, `#D` decision, `#Q` question, `#R` risk, `#F` fact.

The timeline of an invented day:

![Sample timeline of a day](img/howto-sample-day.svg)

With `asb-rhythm` installed, one command walks you through the morning (`/asb-rhythm:day-start`, in Copilot `/day-start`) and one through the evening (`/day-close`). Each step is one of the skills above, only for the modules you switched on, and you can skip any of them.

### A week and a PI

![The skills of every week and every Program Increment](img/howto-rhythm.svg)

With `asb-rhythm`, `/week-start` shows where the week stands and `/week-close` walks through the sweep, the weekly note and the time report.

| Claude Code | GitHub Copilot | What you get |
|---|---|---|
| `/asb-core:triage` | `/triage` | An empty inbox. |
| `/asb-journal:sweep` | `/sweep` | Each open marker moved to its project or area, kept, or dropped. |
| `/asb-journal:weekly` | `/weekly` | A weekly note: what happened, open actions, focus for next week. |
| `/asb-time:report this week` | `/report this week` | Planned against actual per project or area, plus gaps and overlaps. Add `export` for a block to copy into a timesheet tool. |
| `/asb-time:show week` | `/show week` | A treemap of the week. |
| `/asb-pi-cadence:new-pi PI-2027-1 2027-01-04` | `/new-pi PI-2027-1 2027-01-04` | A note with the iterations and their dates. |
| `/asb-pi-cadence:status` | `/status` | Which iteration it is today and what is left. |
| `/asb-role-po:pi-objectives draft` | `/pi-objectives draft` | One note per PI objective. Use `close` at the end of the PI for predictability. |

The treemap of an invented week:

![Sample treemap of a week](img/howto-sample-week.svg)

With the ledger, `assign` gives a project or area an account number, and the time report then also totals per account.

## 6 Your role skills

| Role | Claude Code | GitHub Copilot | What it does |
|---|---|---|---|
| Product Owner | `/asb-role-po:backlog-note` | `/backlog-note` | A dated snapshot of a pasted or exported backlog, with readiness gaps and changes. |
| Product Owner | `/asb-role-po:pi-objectives` | `/pi-objectives` | PI objectives phrased as outcomes (`draft`, `review`, `close`). It never invents business value. |
| System Architect | `/asb-role-architect:adr` | `/adr` | An architecture decision record with options, including doing nothing. |
| System Architect | `/asb-role-architect:nfr` | `/nfr` | A measurable non-functional requirement. It asks you for the target. |
| System Architect | `/asb-role-architect:rcda` | `/rcda` | A question put in terms of risk and cost, to help decide. |

## 7 Connectors

![What each connector reads and writes](img/howto-connectors.svg)

Each integration has a **level**, chosen in its setup:

| Level | Meaning |
|---|---|
| 0 | You paste the content into the chat. Always works. |
| 1 | You drop an export file in `00_Inbox/capture/`. |
| 2 | Read-only through your own connector (an MCP server, a plug between your assistant and a tool). |
| 3 | Also writes, one write at a time, each after your yes. |

**Start at level 0 or 1.** They need no access to anything. If a connector is not reachable, the skill says so and steps down a level.

| Connector | Level 1 reads | Level 3 can write |
|---|---|---|
| Calendar | an `.ics` export | a focus block in your own calendar, no invitees |
| Confluence | an HTML, Word or PDF export | a note as a new page, or an update of a page it published itself |
| Azure DevOps | a CSV export | a new work item, or a comment on one |
| Meeting notes (part of `asb-meetings`) | a transcript or minutes: text, Markdown, VTT, SRT or PDF | nothing; level 2 at most |

You add an MCP server to your assistant in its own settings; signing in happens there. No password or token belongs in your vault. No connector has been tried against a real service (see [what has been tried](#what-has-been-tried)): try level 2 and 3 on something harmless first, and read every preview.

## 8 What gets written and when you are asked

![What happens before anything is written](img/howto-consent.svg)

In both assistants:

- A skill shows what it will write and waits for your yes in the chat. **If you say nothing or ask for a change, nothing is written.**
- Some skills write straight away, because they only record what you just gave: `capture` (unless the text is long or sensitive), a line you add with `daily`, and `new-note` for anything other than a project or area.
- Reading skills change nothing, for example `status`, `report` and `overview`.
- A write outside your vault (level 3) is shown in full first, and logged in the vault afterwards.
- Meeting processing leaves out absence, health, performance and politically sensitive remarks, and tells you that it did.

On top of that, a **guard** watches connector tools that write:

| | Claude Code | GitHub Copilot |
|---|---|---|
| Before a connector write | Asks you once more | In Interactive with manual permissions: asks you once more |
| When nobody would be asked | | In Autopilot, or with permissions that approve by themselves: refuses every connector write; reading still works |

The guards recognise the usual tool names; a server with other names is not covered, so read-only rights on the connector's side are the stronger protection. In Copilot the guards learn the mode from a session log that is not a documented interface, and the older Local chat keeps none. A company setting that allows only managed hooks (`allowManagedHooksOnly`) switches the guards off in VS Code unless an administrator enables the plugin.

Keep a backup of your vault, as of any folder that matters. Version control (git) works well for Markdown.

## 9 Update, switch off, remove

| | Claude Code | GitHub Copilot |
|---|---|---|
| Update | `claude plugin marketplace update art-second-brain`, then `claude plugin update <plugin>@art-second-brain` per plugin, and restart | `git pull` in your copy of the repository, then uninstall each plugin and install it from source again: VS Code keeps its own copy |
| See what is installed | `claude plugin list` | The plugin list in the chat customizations of VS Code |
| Switch a plugin off | `claude plugin disable <plugin>@art-second-brain --scope local` | Disable it in that list |
| Remove it | `claude plugin uninstall <plugin>@art-second-brain --scope local` | Uninstall it in that list |

When you switch a module off, also set it to `false` under `modules` in `90_Meta/Kit-Config.md`, so that other skills stop referring to it. Your notes stay.

## 10 When something fails

| What you see | What to do |
|---|---|
| A skill command does not appear | Check that the assistant runs in your vault folder and that the plugin is installed ([section 9](#9-update-switch-off-remove)), then restart or start a new chat. |
| Two skills have the same name | Type the full name, with the plugin: `/asb-core:setup`. |
| A skill stops with a configuration error | Read the message: it names the fix, usually a setup skill to run. If you edited `Kit-Config.md`, check that its JSON block is still valid. |
| `python3` not found | Install Python 3.10 or newer and open a new terminal or restart VS Code. |
| An Obsidian command is blocked | On purpose: the guard stops calls that would change the wrong note. |
| A time booking is missing from the totals | The time report lists unreadable lines and why. |
| A connector is not used | Run that module's setup again, and check in your assistant that the server is started. |
| Copilot: a skill cannot find its scripts | Check that the chat says **Copilot**, not **Local**, and reinstall the plugin from source. |
| Copilot: a connector write is refused | Set the chat to **Interactive** with manual permissions. |
| The answer looks wrong | Say so before you agree. After a write, correct the note in Obsidian; it is plain text. |

Something else? [Open an issue](https://github.com/makehay-be/art-second-brain/issues). Issues are public: leave out names, company details and note contents.
