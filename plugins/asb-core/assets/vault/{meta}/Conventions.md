---
{{kit:field:title}}: "Conventions"
{{kit:field:type}}: {{kit:value:type:reference}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:meta}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:reference}}
  - meta
---

# Conventions

> [!abstract] One screen, rules only
> Every note follows these rules, and every Claude skill of the ART second brain plugins reads them. Field names and values below match [[Kit-Config]]; if you rename a field or value there, rename it here too. On conflict, [[Kit-Config]] wins.

## 1. Frontmatter fields

| Field | Required | Value / form | Used for |
|---|---|---|---|
| `{{kit:field:title}}` | yes | free text in `"` | display |
| `{{kit:field:type}}` | yes | see §2 | filtering, maps of content |
| `{{kit:field:status}}` | yes | see §2 | review flow, dashboards |
| `{{kit:field:role}}` | for knowledge notes | see §2 | role overviews |
| `{{kit:field:created}}` | yes | `YYYY-MM-DD` | — |
| `{{kit:field:updated}}` | yes | `YYYY-MM-DD`, today on every content change | — |
| `{{kit:field:review}}` | recommended | `YYYY-MM-DD`, next review | review-due list |
| `{{kit:field:up}}` | recommended | `"[[parent]]"` | navigation upward |
| `{{kit:field:related}}` | optional | `["[[x]]", "[[y]]"]` | links (direction: §5) |
| `{{kit:field:source}}` | optional | URL or `[[note]]` | provenance |
| `owner` | for projects | `me` or a name | — |
| `outcome` | for projects | one-line definition of done | — |
| `{{kit:field:tags}}` | yes | see §3 | search filter |
<!--if:role-architect-->
| `decided` / `supersedes` | for ADRs | `YYYY-MM-DD` / `"[[ADR-NNN-…]]"` | decision history |
| `category` / `scope` | for NFRs | ISO 25010 category / systems or flows constrained | NFR catalogue |
<!--endif:role-architect-->
<!--if:role-po-->
| `pi` / `business_value` / `committed` | for PI objectives | PI name / `1`–`10` / `true` or `false` | PI objective overview |
| `snapshot` / `scope` | for backlog snapshots | `YYYY-MM-DD` / team or backlog name | backlog history |
<!--endif:role-po-->
<!--if:module-journal-->
| `date` / `week` | for journal notes | `YYYY-MM-DD` / `YYYY-Www` | journal order and roll-ups; see [[Journal-conventions]] |
<!--endif:module-journal-->
<!--if:module-meetings-->
| `date` | for meeting notes | `YYYY-MM-DD`, the day of the meeting | meeting overview |
<!--endif:module-meetings-->
<!--if:module-ledger-->
| `ledger` | optional, on projects and areas | an account number | accounts; see [[Ledger]] |
<!--endif:module-ledger-->
<!--if:module-time-->
| `for` / `item` / `about` | inline, on booking lines in the daily note | link to a project or area / work item / link to a meeting heading or note | time report; see [[Time-plan]] |
<!--endif:module-time-->

> Add a field only after adding it to this table. An unknown field is invisible to every query.

## 2. Fixed value lists

> Use **exactly** these values. A near-miss (`actief` next to `active`) silently breaks queries.

- **`{{kit:field:type}}`**: `{{kit:value:type:moc}}` · `{{kit:value:type:project}}` · `{{kit:value:type:consideration}}` · `{{kit:value:type:area}}` · `{{kit:value:type:permanent}}` · `{{kit:value:type:reference}}` · `{{kit:value:type:idea}}` · `{{kit:value:type:procedure}}` · `{{kit:value:type:person}}`<!--if:role-architect--> · `{{kit:value:type:adr}}` · `{{kit:value:type:nfr}}`<!--endif:role-architect--><!--if:role-po--> · `{{kit:value:type:pi-objective}}` · `{{kit:value:type:backlog}}`<!--endif:role-po--><!--if:module-journal--> · `{{kit:value:type:daily}}` · `{{kit:value:type:weekly}}`<!--endif:module-journal--><!--if:module-meetings--> · `{{kit:value:type:meeting}}`<!--endif:module-meetings-->
  - `{{kit:value:type:consideration}}`: temporary thinking under a project (child note, `{{kit:field:up}}` to the project hub). When it closes, distil the conclusion into a `{{kit:value:type:permanent}}` or `{{kit:value:type:reference}}` note.
  - `{{kit:value:type:idea}}`: temporary thinking that does not belong to a project yet.
  - `{{kit:value:type:procedure}}`: a repeatable procedure you run again and again on changing input.
  - `{{kit:value:type:person}}`: a light stub for someone who keeps coming back across many notes. One-off mentions stay plain text.
- **`{{kit:field:status}}`**: `{{kit:value:status:idea}}` · `{{kit:value:status:active}}` · `{{kit:value:status:waiting}}` · `{{kit:value:status:done}}` · `{{kit:value:status:archived}}`
- **`{{kit:field:role}}`**: `{{kit:value:role:architect}}` · `{{kit:value:role:po}}` · `{{kit:value:role:shared}}` · `{{kit:value:role:overhead}}`

A role enabled after setup adds its own types to the `{{kit:field:type}}` list above; its setup skill does that for you.

## 3. Tags

Tags are only a **filter** in search and graph; frontmatter is the source. Keep them flat and few:

- `{{kit:field:type}}/<type>`, for example `{{kit:field:type}}/{{kit:value:type:project}}`
- `{{kit:field:role}}/<role>`, for example `{{kit:field:role}}/{{kit:value:role:architect}}`
- a domain tag only when it really filters (for example `nfr`).

## 4. Naming

| Kind | Pattern | Example |
|---|---|---|
| Entry point | `Home` | `Home.md` |
| Hub note (folder note) | exactly the folder name | `{{kit:folder:resources}}/{{kit:folder:resources}}.md` |
| Map of content | `MOC-<name>` | `MOC-Integration` |
| Project folder + hub | `PRJ-<kebab-name>` | `PRJ-event-bus-rollout` |
| Area branch + hub | `<Short-Name>` | `Architectural-runway` |
| Procedure | `Procedure-<from>-to-<to>` or `Procedure-<what>` | `Procedure-inbox-to-home` |
| Template | `_tmpl-<type>` | `_tmpl-project` |
<!--if:module-journal-->
| Daily note | `YYYY-MM-DD` | `2027-03-15` |
| Weekly note | `YYYY-Www` (ISO week) | `2027-W11` |
<!--endif:module-journal-->
<!--if:module-meetings-->
| Meeting note | `Meeting-YYYY-MM-DD-<kebab-name>` | `Meeting-2027-03-15-event-bus-sync` |
<!--endif:module-meetings-->
<!--if:module-pi-cadence-->
| PI note | exactly the folder name of the PI | `PI-2027-1` |
<!--endif:module-pi-cadence-->
| Person stub | `<Full Name>` | `Alex Example` |

> No underscore prefix on hub notes. A hub is named exactly like its folder.

## 5. Flow: from inbox to home

1. **Capture** in `{{kit:folder:inbox}}/`, with minimal frontmatter from the start.
2. **Organise by responsibility**, not by topic:
   - ongoing responsibility → `{{kit:folder:areas}}/<branch>`
   - time-bound outcome → `{{kit:folder:projects}}/PRJ-<name>/`
   - reusable reference → `{{kit:folder:resources}}/`
   - finished or retired → `{{kit:folder:archive}}/`
3. **Distil and express** with links and maps of content.

> [!tip] Link direction for `{{kit:field:related}}`
> Backlinks are automatic; do not add a link back only to see the connection. A `{{kit:field:related}}` link goes both ways when a reader of the other note would miss something without it. `{{kit:field:up}}` and `{{kit:field:source}}` are one-way.

## 6. Writing style

- One idea per paragraph; lead with the conclusion.
- Text for outside readers (mail, wiki, tickets) contains no wikilinks and no vault-only codes: the reader must be able to resolve every reference on the spot.
- Write out abbreviations on first use.
- In tables, a wikilink with an alias escapes its pipe: `[[note\|alias]]`.

## 7. Callouts

Use only Obsidian's built-in callout types: `note`, `abstract`, `info`, `todo`, `tip`, `success`, `question`, `warning`, `failure`, `danger`, `bug`, `example`, `quote`. Any other type renders without colour or icon.

| Type | Use |
|---|---|
| `abstract` | the "what this note is" opening callout |
| `info` | context, side remark |
| `tip` | point of attention without warning weight |
| `question` | open question |
| `warning` | risk, attention needed |
| `danger` | destructive risk, hard warning |
| `example` | example |
