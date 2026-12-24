---
{{kit:field:title}}: "Projects"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[Home]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Projects

> [!abstract] Time-bound outcomes
> One folder per project, named `PRJ-<kebab-name>`, with a hub note of the same name (`{{kit:field:type}}: {{kit:value:type:project}}`). A project has an owner and an outcome: a one-line definition of done. Thinking under a project goes in child notes of type `{{kit:value:type:consideration}}`.
<!--if:dataview-->

```dataview
TABLE {{kit:field:status}}, outcome
FROM "{{kit:folder:projects}}"
WHERE {{kit:field:type}} = "{{kit:value:type:project}}" AND {{kit:field:status}} != "{{kit:value:status:archived}}"
SORT {{kit:field:status}} ASC
```
<!--endif:dataview-->
