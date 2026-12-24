---
{{kit:field:title}}: "ADR"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:resources}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Architecture decision records

> [!abstract] Decisions that are expensive to reverse
> One note per decision: `ADR-NNN-<kebab-name>`, from `_tmpl-adr`. Create them with `/asb-role-architect:adr`. The decision in an accepted ADR is not rewritten: a new ADR supersedes it and the old one is marked as superseded. An analysis such as RCDA may be added as a separate section.
<!--if:dataview-->

```dataview
TABLE {{kit:field:status}}, {{kit:field:created}}
FROM "{{kit:folder:resources}}/ADR"
WHERE {{kit:field:type}} = "{{kit:value:type:adr}}"
SORT file.name ASC
```
<!--endif:dataview-->
