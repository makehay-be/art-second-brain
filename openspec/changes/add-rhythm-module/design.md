# Design

## Decisions

- **`asb-rhythm` depends on `asb-core` and `asb-journal`,** like `asb-time`. Every other module is
  optional: the skill reads `modules` from `Kit-Config.md` and leaves out the steps that are off,
  without mentioning them. Rejected: depending on every module it can use.
- **A step runs the skill of its module; the rhythm copies no logic.** Rejected: copies of the
  other plugins' scripts, which would grow with every module.
- **A module that is on but whose skill is not in the session** is named in one line and skipped.
- **No state of its own.** What is done already follows from the vault (processed meetings,
  booked meetings, closed markers), so running a skill twice is harmless.
- **`day-start` takes over the phrase "start my day"** from the `daily` skill, which keeps
  "open my daily note". Otherwise two skills answer to the same words.

## Risks / Trade-offs

- [A skill that runs other skills can skip a step or a consent] → the trial run checks every step
  and every pause with a real model.
- [GitHub Copilot names skills differently, and running one skill from another is not tried there]
  → try in VS Code before claiming it; if it fails, each step names the command for the user to run.
- [A long day close tires] → one line per step, each can be skipped.
