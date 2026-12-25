# How to use ART second brain

A guide for a Product Owner or System Architect who has never used the suite. You do not need to be a developer: you type a few install commands once, and after that you talk to your assistant.

> **Before you use this at work.** What a skill reads from your vault or from a connected tool becomes part of your AI session. Whether you may use this with company data, or connect it to company tools, is up to your organisation's rules. Check those first.

**Contents:** [1 What it is](#1-what-it-is) · [2 Before you start](#2-before-you-start) · [3 Your first vault](#3-your-first-vault) · [4 Choose your modules](#4-choose-your-modules) · [5 A day, a week, a PI](#5-a-day-a-week-a-program-increment) · [6 Role skills](#6-your-role-skills) · [7 Connectors](#7-connectors) · [8 What gets written](#8-what-gets-written-and-when-you-are-asked) · [9 Update, switch off, remove](#9-update-switch-off-remove) · [10 When something fails](#10-when-something-fails)

The diagrams use ArchiMate 3.2. Icon legend: [ArchiMate 3.2 Reference Cards (The Open Group, free PDF)](https://www.opengroup.org/sites/default/files/docs/downloads/n221p.pdf). Green is off-the-shelf software, blue is an application or data, yellow is a person or a step you take. All sample data in this guide is invented.

## 1 What it is

A "second brain" is a set of notes you can rely on: what was decided, what you promised, who you are waiting for. This suite gives such a set of notes a fixed structure and adds *skills*: commands such as `/asb-journal:daily` that your assistant carries out on those notes.

- The **vault** is an ordinary folder with Markdown files on your computer.
- **Obsidian** is the app you read and edit them in.
- **Claude Code** is the assistant that runs the skills.

![The pieces and how they work together](img/howto-big-picture.svg)

Every module is optional except the core, and no connection to any other tool is ever required.

## 2 Before you start

| You need | Note |
|---|---|
| [Claude Code](https://code.claude.com/docs/en/setup) and an account that can use it | Using skills counts against your usage. |
| Python 3.10 or newer, available as `python3` | No extra packages. |
| [Obsidian](https://obsidian.md) | No community plugin is required. Dataview, Templater and Folder Notes are optional. |

The suite has been tried on macOS. Its automated tests also run on Linux. Windows has not been tried.

## 3 Your first vault

![Five steps from nothing to a first vault](img/howto-first-vault.svg)

**Start with an empty, new folder**, not with notes you care about. The setup never overwrites a file, but an empty folder lets you look around freely. Run all commands *inside* that folder: `--scope local` switches the plugins on for that folder only.

In a terminal (pick the role or roles you hold):

```sh
mkdir my-brain && cd my-brain
claude plugin marketplace add makehay-be/art-second-brain
claude plugin install asb-core@art-second-brain --scope local
claude plugin install asb-role-po@art-second-brain --scope local          # Product Owner
claude plugin install asb-role-architect@art-second-brain --scope local   # System Architect
claude
```

Then, in the Claude Code session that opens:

```
/asb-core:setup
/asb-role-po:setup          # if you hold that role
/asb-role-architect:setup   # if you hold that role
```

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

Try the loop once:

```
/asb-core:capture Ask the platform team how long a test environment takes to set up
/asb-core:triage
```

`capture` writes a note in the inbox. `triage` proposes where each inbox note belongs and moves it after your yes. You can also just say what you want ("put this in my inbox"); the commands are a sure way to get the right skill.

## 4 Choose your modules

Add one module at a time and use it for a while. For each: install it in a terminal inside your vault folder, start `claude` again, and run its setup.

```sh
claude plugin install <plugin>@art-second-brain --scope local
```

| You want | Plugin | Then run | Needs |
|---|---|---|---|
| Daily and weekly notes, tracking of decisions, actions and risks | `asb-journal` | `/asb-journal:setup` | core |
| Meeting notes turned into decisions and actions | `asb-meetings` | `/asb-meetings:setup` | core |
| To book your time and compare it with your plan | `asb-time` | `/asb-time:setup` | journal |
| Program Increments and iterations on a calendar | `asb-pi-cadence` | `/asb-pi-cadence:setup` | core |
| Time per cost account | `asb-ledger` | `/asb-ledger:setup` | core |
| Your calendar in the daily note | `asb-connector-calendar` | `/asb-connector-calendar:setup` | core |
| Confluence pages in and out | `asb-connector-confluence` | `/asb-connector-confluence:setup` | core |
| Azure DevOps backlog in and out | `asb-connector-ado` | `/asb-connector-ado:setup` | core |

A sensible order: core and your role, then journal, then meetings or time, then the rest.

![The modules and what each depends on](img/module-graph.svg)

## 5 A day, a week, a Program Increment

### A day

![A day with the calendar, journal, meetings and time modules](img/howto-day.svg)

| When | Type, for example | What happens |
|---|---|---|
| Morning | `/asb-journal:daily` | Opens today's note and shows what is overdue, due and waiting. |
| Morning, with the calendar | `/asb-connector-calendar:day` | Shows meetings and free slots, puts the meetings in the note after your yes. |
| During the day | `/asb-journal:daily we decided to keep the old payment API until PI 2` | Adds the line with the right marker. |
| After a meeting | `/asb-meetings:process` with your pasted notes | Proposes summary, decisions, actions and risks, and writes them after your yes. |
| End of day | `/asb-time:book payment design from 9:30 to 12` | Proposes booking lines and writes them after your yes. |
| End of day | `/asb-time:show` | Draws the day as a timeline in the note. |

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

### A week and a PI

![The skills of every week and every Program Increment](img/howto-rhythm.svg)

| Type | What you get |
|---|---|
| `/asb-core:triage` | An empty inbox. |
| `/asb-journal:sweep` | Each open marker moved to its project or area, kept, or dropped. |
| `/asb-journal:weekly` | A weekly note: what happened, open actions, focus for next week. |
| `/asb-time:report this week` | Planned against actual per project or area, plus gaps and overlaps. Add `export` for a block to copy into a timesheet tool. |
| `/asb-time:show week` | A treemap of the week. |
| `/asb-pi-cadence:new-pi PI-2027-1 2027-01-04` | A note with the iterations and their dates. |
| `/asb-pi-cadence:status` | Which iteration it is today and what is left. |
| `/asb-role-po:pi-objectives draft` | One note per PI objective. Use `close` at the end of the PI for predictability. |

The treemap of an invented week:

![Sample treemap of a week](img/howto-sample-week.svg)

With the ledger, `/asb-ledger:assign` gives a project or area an account number, and the time report then also totals per account.

## 6 Your role skills

| Role | Type | What it does |
|---|---|---|
| Product Owner | `/asb-role-po:backlog-note` with a pasted or exported backlog | A dated snapshot with readiness gaps and changes since the last one. |
| Product Owner | `/asb-role-po:pi-objectives draft\|review\|close` | PI objectives phrased as outcomes. It never invents business value. |
| System Architect | `/asb-role-architect:adr` | An architecture decision record with options, including doing nothing. |
| System Architect | `/asb-role-architect:nfr` | A measurable non-functional requirement. It asks you for the target. |
| System Architect | `/asb-role-architect:rcda` | A question put in terms of risk and cost, to help decide. |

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

> **What has not been tried.** No connector has been tried against the real service: the calendar, Azure DevOps, Confluence and meeting-note connectors were only tried with local stand-ins and invented data. Treat level 2 and 3 as unproven, try them on something harmless first, and read every preview.

No password or token belongs in your vault; signing in happens in the connector itself.

## 8 What gets written and when you are asked

![What happens before anything is written](img/howto-consent.svg)

- A skill shows what it will write and waits for your yes. **If you say nothing or ask for a change, nothing is written.**
- Some skills write straight away, because they only record what you just gave: `capture` (unless the text is long or sensitive), a line you add with `daily`, and `new-note` for anything other than a project or area.
- Reading skills change nothing, for example `status`, `report` and `overview`.
- A write outside your vault (level 3) is shown in full first, and logged in the vault afterwards. Claude Code also asks before a connector tool that writes. These safety nets recognise the usual tool names; a server with other names is not covered, so read-only rights on the connector's side are the stronger protection.
- Meeting processing leaves out absence, health, performance and politically sensitive remarks, and tells you that it did.

Keep a backup of your vault, as of any folder that matters. Version control (git) works well for Markdown.

## 9 Update, switch off, remove

In a terminal inside your vault folder. Restart Claude Code afterwards.

```sh
claude plugin marketplace update art-second-brain
claude plugin update asb-core@art-second-brain        # repeat per installed plugin
claude plugin list                                    # what is installed
```

Switching a module off takes two steps. Your notes stay.

1. `claude plugin disable asb-time@art-second-brain --scope local`
2. In `90_Meta/Kit-Config.md`, set that module to `false` under `modules`, so that other skills stop referring to it.

`claude plugin uninstall <plugin>@art-second-brain --scope local` removes it altogether.

## 10 When something fails

| What you see | What to do |
|---|---|
| A skill command does not appear | Check that you started `claude` inside the vault folder, run `claude plugin list`, and restart. |
| Two skills have the same name | Type the full name, with the plugin: `/asb-core:setup`. |
| A skill stops with a configuration error | Read the message: it names the fix, usually a setup skill to run. If you edited `Kit-Config.md`, check that its JSON block is still valid. |
| `python3` not found | Install Python 3.10 or newer and open a new terminal. |
| An Obsidian command is blocked | On purpose: the guard stops calls that would change the wrong note. |
| A time booking is missing from the totals | `/asb-time:report` lists unreadable lines and why. |
| A connector is not used | Run that module's setup again; check in Claude Code that the server is connected (`/mcp`). |
| The answer looks wrong | Say so before you agree. After a write, correct the note in Obsidian; it is plain text. |

Something else? [Open an issue](https://github.com/makehay-be/art-second-brain/issues). Issues are public: leave out names, company details and note contents.
