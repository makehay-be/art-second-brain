# Planned modules

`journal`, `meetings`, `time`, `pi-cadence`, `ledger`, `connector-calendar`, `connector-confluence`, `connector-ado` and `rhythm` are available as `asb-journal`, `asb-meetings`, `asb-time`, `asb-pi-cadence`, `asb-ledger`, `asb-connector-calendar`, `asb-connector-confluence`, `asb-connector-ado` and `asb-rhythm`. None of the modules below exists yet as a plugin. They are listed in the order they are expected to arrive. Each one is optional, and the minimal vault never needs any of them.

| Module | Depends on | What it adds | Levels |
|---|---|---|---|
| `server` | core | For an always-on machine: a git safety net that commits the vault every quarter hour, webhook receivers, folder watchers, scheduled runs of other skills, a local page server. | enables level 4 |

Still open for `asb-connector-confluence`: a trial against the real service, and images and attachments.

Still open for `asb-connector-ado`: a trial against the real service, and filling PI hubs from iterations.

Still open for `asb-meetings`, which covers levels 0 (paste), 1 (file-drop) and 2 (your own meeting-notes connector, read-only) today: level 4, a webhook on a new recording (needs `server`).

Still open for `asb-pi-cadence`: reading the PI and iteration dates from a backlog tool (needs a connector).

Still open for `asb-ledger`: importing the account tree, colours and a picture per account.

Still open for `asb-time`: reading from (level 2) or writing to (level 3) a timesheet tool.
