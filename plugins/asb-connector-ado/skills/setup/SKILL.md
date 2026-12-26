---
name: setup
description: "Adds the Azure DevOps connector to an ART second brain vault: enables it in Kit-Config, sets how the backlog comes in (paste, CSV export, or your own connector, read-only or with two guarded writes), and records project and team. Idempotent, never overwrites. Use when the user says 'connect Azure DevOps', 'add the backlog connector', 'I want to read my sprint from DevOps', or runs /asb-connector-ado:setup."
argument-hint: ""
---

# Setup: Azure DevOps connector

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and, for the second, the folder the user has open (the current working directory of your shell, never a folder the assistant keeps for itself such as one under `~/.copilot`), here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

1. **Look for the connector.** Search the session's tools for those of an Azure DevOps MCP server (names such as `wit_work_item`, `work`, `core_list_projects`). Do not call a write tool.
2. **Plan** (writes nothing; `--module connector-ado` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module connector-ado --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
3. **Pause.** Show the plan as a list of files with their action, in the message before the question. In the same round ask for consent, the project, the team, and the level:
   - **1, file-drop** (recommended without connector): CSV exports dropped in `<inbox>/capture/`; pasting still works;
   - **2, connector, read-only** (recommended with connector): reads items, iterations and capacity;
   - **3, connector, write**: also creates a work item or adds a comment, each after your yes;
   - **0, manual**: paste only.
   Offer 2 and 3 only when step 1 found the tools. Otherwise say how to add the server: the hosted server or the local one, described at <https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server>; then run this setup again. A level already set above 0: keep it unless the user asks to change it.
4. **Test one read** at level 2 or 3: list the projects, or the current iteration of the team. When it fails, say what failed and set level 1.
5. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module connector-ado --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on);
   - set `levels.ado` in `Kit-Config.md` to the chosen level, and run `kit_contract.py check` to validate;
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
   - `Edit` the table in `<meta>/Backlog-connection.md` with the project, team and area path the user gave. Leave unknown cells empty.
6. **Tell the user** what is protected: Claude Code asks before every known write tool of the server runs, also outside these skills. A server with other tool names is not covered. At level 2 the server's own read-only mode (header `X-MCP-Readonly`) is the stronger protection.

Wrap up. Next step: `/asb-connector-ado:fetch`.
