---
{{kit:field:title}}: "ART coordination"
{{kit:field:type}}: {{kit:value:type:area}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:role}}: {{kit:value:role:po}}
{{kit:field:up}}: "[[Product-Owner]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:area}}
  - {{kit:field:role}}/{{kit:value:role:po}}
---

# ART coordination

> [!abstract] Responsibility
> Represent the team on the train: PI planning, PO sync, dependencies with other teams, and the train's objectives.
<!--if:dataview-->

```dataview
LIST
WHERE contains(file.folder, this.file.folder) AND file.name != this.file.name
SORT file.name ASC
```
<!--endif:dataview-->
