---
{{kit:field:title}}: "Product Owner"
{{kit:field:type}}: {{kit:value:type:area}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:role}}: {{kit:value:role:po}}
{{kit:field:up}}: "[[{{kit:folder:areas}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:area}}
  - {{kit:field:role}}/{{kit:value:role:po}}
---

# Product Owner

> [!abstract] Responsibility
> The Product Owner role: own the team backlog, represent the customer to the team, and contribute to the train's PI objectives.

## Branches

- [[Backlog-management]]: team backlog content, refinement and readiness.
- [[Team-events]]: planning, review, retrospective and the daily rhythm of the team.
- [[ART-coordination]]: PI planning, PO sync, dependencies and the train's cadence.
- [[Stakeholders]]: the people and teams whose needs feed the backlog.
<!--if:dataview-->

```dataview
LIST
WHERE contains(file.folder, this.file.folder) AND file.name != this.file.name
SORT file.name ASC
```
<!--endif:dataview-->
