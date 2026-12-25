# How a rhythm runs

> **When:** in the four skills of `asb-rhythm`, after Stage 0.

A rhythm is an order, nothing more. It has no notes, settings or state of its own, and it copies no logic of another module.

## The steps

- Take `modules` and `levels` from the Stage 0 JSON. Leave out every step whose module is off, and **never mention it**. Number only the steps that remain.
- Open with one line that lists those steps, and say that each can be skipped.
- Run them one at a time, in order. Start each with `Step n of m: name`.
- A step with nothing to do gets one line. Then go on.
- "Skip" leaves out the current step. "Stop" ends the rhythm.

## Running the skill of a step

- Load the named skill and follow it **completely**, with its own Stage 0, questions and pause. Never do its work from memory, and never call the scripts of another plugin yourself.
- Claude Code: the skill is `plugin:skill`, such as `asb-journal:daily`. GitHub Copilot: a skill with a unique name is just `daily`.
- **The rhythm adds no consent and removes none.** A yes covers only the step that asked for it. At a pause, end your turn; after the answer, finish that step, then start the next one without being asked.
- A module that is on but whose skill is not available in the session: say so in one line, name the plugin to install, and go on.

## Wrap-up

Two to four lines: what was written and where, and what was skipped or left open.
