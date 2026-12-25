# How a rhythm runs

> **When:** in the four skills of `asb-rhythm`, after Stage 0.

A rhythm is an order, nothing more. It has no notes, settings or state of its own, and it copies no logic of another module.

## The steps

- Take `modules` and `levels` from the Stage 0 JSON. Leave out every step whose module is off, and **never mention it**. Number only the steps that remain.
- **Before anything else**, also before the first skill or script of a step, write the opening line as text: the numbered steps that remain, and that each can be skipped.
- Run them one at a time, in order. **Before the first tool call of a step**, write `Step n of m: name` as text, also when there is only one step and when the step turns out to have nothing to do. In another language keep the same form.
- What the skill of a step would show, show it, also when it asks nothing.

## The message that ends your turn

Text written between two tool calls may never reach the user. So **the message that ends your turn repeats every step since your previous message**, in order, each under its own `Step n of m: name` heading with what that step found or did: the lists, the times, the free slots, "nothing to do". A step that the skill itself would number is not numbered twice. Then, last, the question of the step that waits for an answer. Only running tools and ending with a summary or a question is not enough.
- A step with nothing to do gets one line. Then go on.
- "Skip" leaves out the current step. "Stop" ends the rhythm.

## Running the skill of a step

- Load the named skill and follow it **completely**, with its own Stage 0, questions and pause. Never do its work from memory, and never call the scripts of another plugin yourself.
- Claude Code: the skill is `plugin:skill`, such as `asb-journal:daily`. GitHub Copilot: a skill with a unique name is just `daily`.
- **The rhythm adds no consent and removes none.** A yes covers only the step that asked for it. At a pause, end your turn; after the answer, finish that step, then start the next one without being asked.
- A module that is on but whose skill is not available in the session: say so in one line, name the plugin to install, and go on.

## Wrap-up

Two to four lines: what was written and where, and what was skipped or left open.
