---
{{kit:field:title}}: "Quality and NFRs"
{{kit:field:type}}: {{kit:value:type:area}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:role}}: {{kit:value:role:architect}}
{{kit:field:up}}: "[[Architect]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:area}}
  - {{kit:field:role}}/{{kit:value:role:architect}}
---

# Quality and NFRs

> [!abstract] Responsibility
> Define non-functional requirements as constraints on the backlog, and check that the solution meets them.
<!--if:dataview-->

```dataview
LIST
WHERE contains(file.folder, this.file.folder) AND file.name != this.file.name
SORT file.name ASC
```
<!--endif:dataview-->
