---
{{kit:field:title}}: "Time plan"
{{kit:field:type}}: {{kit:value:type:reference}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:meta}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:reference}}
  - meta
---

# Time plan

> [!abstract] How your time should be divided, and how to book it
> `/asb-time:report` compares your bookings with this table.

## Plan

A share is a percentage of the time you work. A project or area includes the notes in the folders below it. Write `not worked` for time that does not count, such as leave.

| Project or area | Share |
|---|---|
| [[Leave]] | not worked |

## Booking

One line per booking, under `## Time` in the daily note:

```markdown
- 09:00-10:30 What you did [for:: [[Project or area]]] [item:: 1234]
- 45m What you did [for:: [[Project or area]]] [about:: [[Note you worked on]]]
```

- Start with a time range on that day, or a duration: `45m`, `1h`, `1h30m` or `1.5h`.
- `for` is a link to exactly one project or area. `item` is an optional work item.
- `about` is an optional link to the note you worked on, or to a heading in this daily note: `[about:: [[#Heading|meeting]]]`. Leave the colon out of a heading link: `10:30` becomes `10 30`.
- `/asb-time:book` writes these lines for you.
