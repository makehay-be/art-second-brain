---
{{kit:field:title}}: "Journal conventions"
{{kit:field:type}}: {{kit:value:type:reference}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:meta}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:reference}}
  - meta
---

# Journal conventions

> [!abstract] Seven markers, one checkbox per task
> Mark a line while you write; sweep it to its home later. These rules extend [[Conventions]].

## Markers

The letters come from `markers` in [[Kit-Config]], which wins over this note. Changed them after setup? Update the letters here too.

| Marker | Means | Form |
|---|---|---|
| `#{{kit:marker:action}}` | **Action** you commit to: it has a due date or a planned moment | `- [ ] #{{kit:marker:action}} text [owner:: me] 📅 YYYY-MM-DD` |
| `#{{kit:marker:candidate}}` | **Candidate**: your own work without a date or moment yet | `- #{{kit:marker:candidate}} text` |
| `#{{kit:marker:waiting}}` | **Waiting for** someone else | `- #{{kit:marker:waiting}} text [owner:: name]` |
| `#{{kit:marker:decision}}` | **Decision**: a choice, with what you rejected | `- #{{kit:marker:decision}} text` |
| `#{{kit:marker:question}}` | **Question** without an answer | `- #{{kit:marker:question}} text` |
| `#{{kit:marker:risk}}` | **Risk** or blocker | `- #{{kit:marker:risk}} text` |
| `#{{kit:marker:fact}}` | **Fact** or observation worth keeping | `- #{{kit:marker:fact}}/<subtype> text` |

Only `#{{kit:marker:action}}` is a checkbox. The other markers are plain bullets, so task queries stay short.

## Fact subtypes

A subtype says what a fact is about, and so where it goes. A bare `#{{kit:marker:fact}}` is valid; the sweep then asks for one. There is no second tag.

| Subtype | A fact about | Home |
|---|---|---|
| `system` | an application or system, including cost and lifecycle | the reference note of that system, `## Facts` |
| `design` | how a solution behaves or is designed, its scope and data (no choice between alternatives) | the system note or the project |
| `progress` | state of a project or feature | the project, `## Log` |
| `dependency` | what depends on another team or system | the project `## Log`, or the system note |
| `metric` | a number or measurement | the area or planning note that uses it |
| `ruling` | a decision taken without a rejected alternative (otherwise `#{{kit:marker:decision}}`) | the area that owns the roadmap or portfolio |
| `principle` | a principle or fixed constraint the work starts from | a pattern or quality-requirement note in resources |
| `way-of-working` | how roles or teams work together (not a task or an agreement: `#{{kit:marker:waiting}}` or `#{{kit:marker:decision}}`) | the working-agreement note of the area |
| `planning` | a rule or date for events and team planning | the planning note of the area |
| `regulation` | a compliance or contractual demand | the policy reference note |
| `expectation` | what a stakeholder expects | the stakeholder note |
| `person` | a person or a viewpoint that affects the collaboration; start with the name | the person note |

`## Facts`, `## Log` and similar headings are added on first use. Dated facts carry the date of the journal line.

**Never move:** absence, capacity, and personal or politically sensitive matters. `#{{kit:marker:fact}}/person` is work-related only, never goes to resources, and HR or performance signals are dropped.

## Closing

- **Action done:** `- [x] … ✅ YYYY-MM-DD`. **Cancelled:** `- [-] …`.
- **Any other marker handled:** append `✖ YYYY-MM-DD → [[note]]` (it moved) or `✖ YYYY-MM-DD reason` (dropped). The line stays where it is.
- **Candidate promoted:** edit the line into an `#{{kit:marker:action}}` action. Do not add a second line.

## One canonical checkbox

A task has exactly **one** checkbox in the vault. Weekly notes and overviews link to it; they never copy it. The same holds for every marker: an overview repeats the text with a link, without the `#X`.

## Open points

A question or risk that outlives the week gets a code in the note that owns it, under `## Open points`:

```markdown
- [ ] **OP-<CONTEXT>-<NR>** — text ^op-context-nr
```

Refer to it elsewhere with `[[note#^op-context-nr|OP-CONTEXT-NR]]`. Checking the box means answered.
