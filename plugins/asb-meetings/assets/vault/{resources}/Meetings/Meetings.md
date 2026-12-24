---
{{kit:field:title}}: "Meetings"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:resources}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Meetings

> [!abstract] One note per meeting
> `Meeting-YYYY-MM-DD-<kebab-name>`, from `_tmpl-meeting`. Create them with `/asb-meetings:process`.
<!--if:dataview-->

```dataview
TABLE date, {{kit:field:status}}
FROM "{{kit:folder:resources}}/Meetings"
WHERE {{kit:field:type}} = "{{kit:value:type:meeting}}"
SORT date DESC
```
<!--endif:dataview-->
