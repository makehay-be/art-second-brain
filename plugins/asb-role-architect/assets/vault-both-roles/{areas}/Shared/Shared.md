---
{{kit:field:title}}: "Shared"
{{kit:field:type}}: {{kit:value:type:area}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:role}}: {{kit:value:role:shared}}
{{kit:field:up}}: "[[{{kit:folder:areas}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:area}}
  - {{kit:field:role}}/{{kit:value:role:shared}}
---

# Shared

> [!abstract] Responsibility
> Work that serves both roles at once, and the tension between them: when the architect in you and the product owner in you would decide differently, write down the conflict and how you resolved it here.
<!--if:dataview-->

```dataview
LIST
WHERE contains(file.folder, this.file.folder) AND file.name != this.file.name
SORT file.name ASC
```
<!--endif:dataview-->
