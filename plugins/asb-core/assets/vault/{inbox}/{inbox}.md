---
{{kit:field:title}}: "Inbox"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[Home]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Inbox

> [!abstract] Capture first, decide later
> New material lands here **with frontmatter from the start** (title, type, status, created, tags). Move it out with `/asb-core:triage`. The subfolder `capture/` is the drop zone for exports and files (integration level 1).
<!--if:dataview-->

```dataview
LIST
FROM "{{kit:folder:inbox}}"
WHERE file.name != this.file.name
SORT file.ctime ASC
```
<!--endif:dataview-->
