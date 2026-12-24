---
{{kit:field:title}}: "Journal"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[Home]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Journal

> [!abstract] What lives here
> One note per day in `YYYY/YYYY-MM/`, one note per ISO week in `YYYY/`. Capture as it happens; sweep the markers to their home once a week. Rules: [[Journal-conventions]].
<!--if:dataview-->

## Open actions

```dataview
TASK
FROM "{{kit:folder:journal}}"
WHERE !completed AND status != "-" AND contains(text, "#{{kit:marker:action}}")
```
<!--endif:dataview-->
