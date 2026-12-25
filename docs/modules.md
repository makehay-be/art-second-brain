# Planned modules

`journal`, `meetings`, `time` and `connector-ado` are available as `asb-journal`, `asb-meetings`, `asb-time` and `asb-connector-ado`. None of the modules below exists yet as a plugin. They are listed in the order they are expected to arrive. Each one is optional, and the minimal vault never needs any of them.

| Module | Depends on | What it adds | Levels |
|---|---|---|---|
| `ledger` | core | A numbered account tree overlaid on the areas, and a `ledger` field linking knowledge to accounts. Codes, colours, leave code and guardrails come from `Kit-Config.md`. | — |
| `connector-confluence` | core | Wiki pages as input for notes, and guarded publishing with preview, apply and revert. | 0 paste · 1 HTML/PDF export · 2 API read · 3 preview/apply/revert |
| `connector-calendar` | core | Meetings of the day into the journal, free slots, focus blocks. | 0 type · 1 .ics drop · 2 calendar read · 3 focus-block write |
| `pi-cadence` | core | PI folders and hubs with start and end dates, iterations, PI objectives per PI. | — |
| `server` | core | For an always-on machine: a git safety net that commits the vault every quarter hour, webhook receivers, folder watchers, scheduled runs of other skills, a local page server. | enables level 4 |

Still open for `asb-connector-ado`: a trial against the real service, and filling PI hubs from iterations once `pi-cadence` exists.

Still open for `asb-meetings`, which covers levels 0 (paste) and 1 (file-drop) today: level 2, a meeting-notes MCP server, and level 4, a webhook on a new recording (needs `server`).

Still open for `asb-time`: accounts once `ledger` exists, and reading from (level 2) or writing to (level 3) a timesheet tool.
