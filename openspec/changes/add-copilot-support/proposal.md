# GitHub Copilot support

## Why

The suite ships as Claude Code plugins. The repository should also work with GitHub Copilot,
from the same source, without a second copy of any plugin.

## What was tried (2026-12-25)

GitHub Copilot CLI 1.0.129 on Linux, with a scripted stand-in for the model. This shows what
Copilot does with the plugins; it does not show how a real model follows the skills.

| Subject | Result |
|---|---|
| Marketplace and plugins | `.claude-plugin/` is read as it is; install and skill loading work |
| Skill names | Unique names load bare (`daily`); shared names need the plugin (`asb-time:setup`) |
| `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PROJECT_DIR}` in skill text | **Not replaced**, and empty in the shell. Every script call is broken unless the model repairs the path itself |
| The same two variables in hooks | Set |
| Obsidian CLI guard (`asb-core`) | Fires and blocks. The reason is lost: the model only sees "exit code 2" |
| Connector guards of the connector plugins | **Never fire.** Copilot names a tool `server-tool`, the guards expect `mcp__server__tool`; invented writes went through with `--allow-all` |
| An "ask" from a guard that does fire | Without a person to ask, the call is refused |
| Dependencies | **Not installed.** `asb-journal` alone leaves out `asb-core`, and with it the Obsidian guard |

## Per surface

| Surface | Today | After this change |
|---|---|---|
| Copilot CLI | Skills load, scripts and connector guards fail | Supported, after a trial run with a real model |
| VS Code (agent mode) | Not tried. Its documentation says it reads the Claude plugin format; the older local harness ignores hook matchers | Claimed only after a trial run |
| Cloud agent, other editors | Not tried. The cloud agent treats "ask" as "deny" | Out of scope |

A company setting that allows only managed hooks (`allowManagedHooksOnly`) switches the guards
off in VS Code unless an administrator enables the plugin. The documentation will say so.

## What Changes

1. **Paths**: every skill gets the same short line that says how to resolve the two variables
   when the tool did not fill them in (the plugin root is two folders above the skill folder,
   the vault is the session folder). A test keeps the line identical. Claude is unaffected.
2. **Connector guards**: matchers and scripts accept both tool name forms. Each script decides
   for itself whether a tool is its business, so a surface that ignores matchers asks no more
   than it should. Tests cover both forms.
3. **Obsidian guard**: refuses with a JSON "deny" and the reason, which both tools show.
4. **Dependencies**: install instructions for Copilot name `asb-core` first; setup skills give
   the Copilot command next to the Claude one.
5. **Repeatable check**: a script runs Copilot CLI (pinned version) with the scripted model and
   verifies install, skill loading and that each guard fires. It runs in CI.
6. **README**: a short table of what is supported where, claiming only what was tried.

## Out of scope

A second copy of the plugins, other editors, the Copilot cloud agent, Windows.

## Order and open points

- The connector plugins add the guards this change fixes, so it lands after them, in one
  pull request.
- A trial run with a real model is needed, in Copilot CLI and in VS Code.

## Capabilities

### New Capabilities

- `copilot`: the skills and the guards behave the same in Claude Code and GitHub Copilot.

## Impact

All plugins (version bump), `shared/`, `scripts/`, `tests/`, CI, README.
