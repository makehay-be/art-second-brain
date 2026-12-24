---
{{kit:field:title}}: "Architect"
{{kit:field:type}}: {{kit:value:type:area}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:role}}: {{kit:value:role:architect}}
{{kit:field:up}}: "[[{{kit:folder:areas}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:area}}
  - {{kit:field:role}}/{{kit:value:role:architect}}
---

# Architect

> [!abstract] Responsibility
> The System Architect role: define and communicate the shared technical and architectural vision of the train, and keep the runway ahead of the features.

## Branches

- [[Vision-and-solution-intent]]: the architectural vision, solution intent and its decisions.
- [[Architectural-runway]]: enablers that keep the runway ahead of the features that need it.
- [[Quality-and-NFRs]]: non-functional requirements and the quality they protect.
- [[Alignment-and-guidance]]: guiding teams, communities of practice and architecture forums.
<!--if:dataview-->

```dataview
LIST
WHERE contains(file.folder, this.file.folder) AND file.name != this.file.name
SORT file.name ASC
```
<!--endif:dataview-->
