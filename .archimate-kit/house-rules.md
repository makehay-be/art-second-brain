# House rules for archimate-kit in this repository

Overlay for the `archimate-kit` plugin, which generates the diagrams in `docs/img/`. The plugin reads this file at the start of every run and lets it override its defaults.

- Labels in English. Reading direction in every relation label (`→`, `←`, `↑`, `↓`).
- Technology layer (green) only for off-the-shelf software (Claude Code, Obsidian). Everything this repository builds is application layer.
- Diagrams are landscape. Regenerate with the command in the spec's `_provenance` key; never edit an SVG by hand.

## Project-specific nesting rules

```json notation-rules
{
  "policy": {"allow": ["standard", "tolerated", "deviation"], "warn": []},
  "nesting": [
    {"container": ["Technology_SystemSoftware"], "nested": ["Application_Component"], "relation": "serving", "direction": "source", "when": "Only when serving means hosting: the platform runs the component.", "rationale": "Claude Code hosts the installed plugin (skill-runtime view)."},
    {"container": ["Application_Component"], "nested": ["Application_Process"], "relation": "assignment", "direction": "source", "when": "Twin of Application_Component contains Application_Function (assignment, tier A): the component performs the process.", "rationale": "The plugin performs the skill run (skill-runtime view)."},
    {"container": ["Technology_SystemSoftware"], "nested": ["Application_DataObject"], "relation": "realization", "direction": "source", "when": "Only when the data object exists solely as a file of this platform; derived realization without drawing the artifact.", "rationale": "Kit-Config.md and the notes are files in the Obsidian vault (skill-runtime view)."}
  ]
}
```
