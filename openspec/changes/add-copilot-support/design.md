# Design: GitHub Copilot support

## Context

Copilot CLI reads the Claude plugin format, sets `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR`
for hooks, and sends a PreToolUse payload with `tool_name` and `tool_input`. It does not fill
those variables in skill text, and names a tool of an MCP server `server-tool`.

## Decisions

- **One sentence per skill for the paths**, not a second build of the skills. It names the
  variables without `${}`, so Claude Code leaves the sentence as written. A unit test keeps it
  identical everywhere. Alternative: relative paths in every command, which would change how the
  skills work in Claude Code.
- **Guards answer with JSON** (`permissionDecision`), never only with exit code 2: Copilot drops
  the stderr text.
- **Guard scripts decide for themselves** whether a tool is theirs, because a surface may ignore
  the matcher.
- **One helper for tool names** (`shared/scripts/tool_names.py`). `server-tool` and
  `mcp_server_tool` do not say where the server name ends, so every possible tool name is tried
  and a name with a write verb in it always asks. `mcp__server__tool` is judged as before.
  VS Code cuts a server name to 13 characters, so the calendar guard also knows a tool that
  writes an event.
- **Refuse where nobody is asked.** VS Code in Autopilot approves a hook's "ask" itself
  (seen in the trial run). The hook input has no mode, so `shared/scripts/unattended.py` reads
  it from the session log; when that fails the guard asks as before.
- **A scripted model in the check**: it needs no account and gives the same result every run.
  It proves what Copilot does with the plugins, not how a model follows a skill.

## Risks

- A real model may not follow the sentence about paths. Mitigation: trial run before the README
  claims support.
- Copilot changes fast; the check pins a version and needs a deliberate bump.
