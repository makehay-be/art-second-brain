---
{{kit:field:title}}: "PI"
{{kit:field:type}}: {{kit:value:type:area}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:role}}: {{kit:value:role:shared}}
{{kit:field:up}}: "[[{{kit:folder:areas}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:area}}
---

# PI

> [!abstract] Responsibility
> The calendar of the train: one folder per Program Increment (PI), with a note that holds its iterations.
<!--if:dataview-->

```dataview
LIST
WHERE contains(file.folder, this.file.folder) AND file.name = regexreplace(file.folder, ".*/", "") AND file.name != this.file.name
SORT file.name ASC
```
<!--endif:dataview-->
