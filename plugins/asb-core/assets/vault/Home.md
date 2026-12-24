---
{{kit:field:title}}: "Home"
{{kit:field:type}}: {{kit:value:type:moc}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:moc}}
---

# Home

> [!abstract] Your entry point
> This vault is organised by **responsibility**, not by topic. Capture everything in the inbox first, then move it to where the responsibility lives.

## Where things go

| Folder | What lives there |
|---|---|
| [[{{kit:folder:inbox}}]] | Capture. Empty it regularly. |
| [[{{kit:folder:projects}}]] | Time-bound outcomes with a definition of done. |
| [[{{kit:folder:areas}}]] | Ongoing responsibilities of your role(s). |
| [[{{kit:folder:resources}}]] | Reusable reference material, independent of role. |
| [[{{kit:folder:archive}}]] | Frozen material. |
| [[{{kit:folder:moc}}]] | Maps of content across folders. |
| [[{{kit:folder:meta}}]] | Conventions, templates and the kit configuration. |
<!--if:module-journal-->
| [[{{kit:folder:journal}}]] | Daily and weekly notes. |
<!--endif:module-journal-->

## Rules of the house

- [[Conventions]]: frontmatter fields, values, naming and the flow from inbox to its home.
- [[Kit-Config]]: which roles and modules are on.
<!--if:dataview-->

## Open inbox items

```dataview
TABLE {{kit:field:type}}, {{kit:field:created}}
FROM "{{kit:folder:inbox}}"
WHERE file.name != "{{kit:folder:inbox}}"
SORT {{kit:field:created}} ASC
```

## Due for review

```dataview
TABLE {{kit:field:review}}, {{kit:field:status}}
WHERE {{kit:field:review}} AND {{kit:field:review}} <= date(today)
SORT {{kit:field:review}} ASC
```
<!--endif:dataview-->
