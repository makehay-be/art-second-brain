---
{{kit:field:title}}: "NFR catalogue"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:resources}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# NFR catalogue

> [!abstract] Non-functional requirements, one per note
> One note per requirement: `NFR-<category>-<kebab-name>`, from `_tmpl-nfr`. Create them with `/asb-role-architect:nfr`. Categories follow ISO 25010: performance efficiency, reliability, security, maintainability, compatibility, usability, portability, functional suitability.
<!--if:dataview-->

```dataview
TABLE category, {{kit:field:status}}
FROM "{{kit:folder:resources}}/NFR-catalogue"
WHERE {{kit:field:type}} = "{{kit:value:type:nfr}}"
SORT category ASC
```
<!--endif:dataview-->
