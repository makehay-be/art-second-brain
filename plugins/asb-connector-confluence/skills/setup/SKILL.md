---
name: setup
description: "Adds the Confluence connector to an ART second brain vault: enables it in Kit-Config, sets how pages come in (paste, export file, or your own connector, read-only or with guarded publishing), and records site and space. Idempotent, never overwrites. Use when the user says 'connect Confluence', 'add the wiki connector', 'I want to publish notes to Confluence', or runs /asb-connector-confluence:setup."
argument-hint: ""
---

# Setup: Confluence connector

Vault root: `${CLAUDE_PROJECT_DIR}`.
Paths: a tool that fills in the two variables below shows real folders. If they still read as `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR` in braces, put the folder two levels above this skill's base directory for the first and the session folder for the second, here and in every file this skill reads.

## Stage 0

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`, then run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py check --vault ${CLAUDE_PROJECT_DIR}`.
Exit 2 with "not found": the minimal vault is missing. Tell the user to run `/asb-core:setup` first and stop.

## Steps

1. **Look for the connector.** Search the session's tools for those of a Confluence or Atlassian MCP server (names such as `searchConfluence`, `getConfluenceContent`, `getConfluencePage`, `confluence_get_page`). Do not call a write tool.
2. **Plan** (writes nothing; `--module connector-confluence` previews the module):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py plan --vault ${CLAUDE_PROJECT_DIR} --module connector-confluence --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
3. **Pause.** Show the plan as a list of files with their action, in the message before the question. In the same round ask for consent, the site address and space, and the level:
   - **1, file-drop** (recommended without connector): page exports dropped in `<inbox>/capture/`; pasting still works;
   - **2, connector, read-only** (recommended with connector): reads pages;
   - **3, connector, write**: also publishes a note as a page, and updates pages published this way, each after your yes;
   - **0, manual**: paste only.
   Offer 2 and 3 only when step 1 found the tools. Otherwise say how to add the server: the official Atlassian server, `https://mcp.atlassian.com/v2/mcp`, described at <https://github.com/atlassian/atlassian-mcp-server>, is for Confluence Cloud only; other hosting needs its own server or level 1. Then run this setup again. A level already set above 0: keep it unless the user asks to change it.
4. **Test one read** at level 2 or 3: list the spaces. When it fails, say what failed and set level 1.
5. **Enable and apply**:
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/kit_contract.py enable --module connector-confluence --vault ${CLAUDE_PROJECT_DIR}` (no-op if already on);
   - set `levels.confluence` in `Kit-Config.md` to the chosen level, and run `kit_contract.py check` to validate;
   - `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/scaffold.py apply --vault ${CLAUDE_PROJECT_DIR} --assets ${CLAUDE_PLUGIN_ROOT}/assets/vault`
   - `Edit` the table in `<meta>/Wiki-connection.md` with what the user gave. Leave unknown cells empty.
6. **Tell the user** what is protected: a guard makes the assistant ask before a write tool of the server runs, also outside these skills, when the tool has "Confluence" in its name or is the server's general write tool, and refuses a Confluence tool aimed at a page that was not published from this vault. In Copilot's Autopilot, or when Copilot approves by itself, it refuses every write. Only when this session is in VS Code: add that this guard has not been tried there yet. A server with other tool names is not covered. Giving the connector read-only rights at level 2 is the stronger protection.

Wrap up. Next step: `/asb-connector-confluence:fetch`.
