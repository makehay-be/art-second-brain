#!/usr/bin/env python3
"""guard_confluence_writes — PreToolUse hook on the tools of a Confluence MCP server.

Makes the assistant ask before a tool that writes, also outside the skills of
this plugin. A tool that is not known to only read counts as a write. A
Confluence tool aimed at a page that was not published from this vault is
refused: the skills only write to their own pages.
"""

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import tool_names  # noqa: E402
import unattended  # noqa: E402

READ = re.compile(r"^(confluence_)?(get|list|search|download|export|diff|resolveConfluenceContentMacros)([_A-Z]|$)")


GENERAL = ("executeWrite", "executeDestructive")


def mine(name: str) -> bool:
    """Not every surface keeps to the matcher: judge only wiki tools."""
    found = tool_names.candidates(name)
    return name.startswith("mcp__") or bool(found) and ("onfluence" in name or any(t in GENERAL for t in found))


def not_published(args: dict, cwd: str = "") -> str:
    """Why a target page is off limits, when it is not in the register, else ''."""
    page = next((args[k] for k in ("pageId", "page_id", "contentId", "id") if args.get(k)), None)
    vault = os.environ.get("CLAUDE_PROJECT_DIR") or cwd
    if page is None or not vault:
        return ""
    try:
        import publish
        if publish.status(Path(vault), page=str(page)) is None:
            return (f"Page {page} was not published from this vault, and this plugin only writes to "
                    "pages it published. Change the page in the wiki itself.")
    except Exception:
        pass
    return ""


def main() -> None:
    data = {}
    try:
        data = json.load(sys.stdin)
        name = str(data.get("tool_name") or "")
        cwd = str(data.get("cwd") or "")
        args = data.get("tool_input") or {}
    except Exception:
        name, cwd, args = "", "", {}
    if name and (not mine(name) or tool_names.reads(name, READ.match)):
        return
    tool = name.split("__")[-1]
    decision, reason = "ask", f"This writes through the wiki connector: {tool or 'an unreadable call'}."
    # The general write tools also serve other products, so only a Confluence tool is refused.
    if isinstance(args, dict) and "onfluence" in tool and not tool.endswith(GENERAL):
        refused = not_published(args, cwd)
        if refused:
            decision, reason = "deny", refused
    refused = unattended.refusal(data) if decision == "ask" and isinstance(data, dict) else ""
    if refused:
        decision, reason = "deny", refused
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }}))


if __name__ == "__main__":
    main()
