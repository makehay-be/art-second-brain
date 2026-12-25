#!/usr/bin/env python3
"""guard_ado_writes — PreToolUse hook on the tools of an Azure DevOps MCP server.

Makes Claude Code ask before a tool that writes, also outside the skills of
this plugin. The server name is the user's choice, so tools are recognised by
their own names. A tool that is not known to only read counts as a write.
It never blocks: the user decides.
"""

import json
import re
import sys

# Tools that only read and have no read verb in their name.
READ_TOOLS = {
    "work", "wiki", "wit_work_item", "wit_work_item_type", "wit_work_item_attachment",
    "wit_query", "wit_query_by_wiql", "wit_backlog", "pipelines_build", "pipelines_build_log",
    "pipelines_definition", "pipelines_run", "pipelines_artifact", "repo_pull_request",
    "repo_pull_request_org", "repo_pull_request_thread", "repo_repository", "repo_branch",
    "repo_file", "testplan", "testplan_test_run", "test_results", "advsec_alerts",
    "enterprise_live_migration",
}
READ_VERB = re.compile(r"(^|_)(get|list|show|search)(_|$)")


def reads_only(tool: str) -> bool:
    if tool in READ_TOOLS:
        return True
    return not tool.endswith("_write") and bool(READ_VERB.search(tool))


def main() -> None:
    try:
        data = json.load(sys.stdin)
        tool = str(data.get("tool_name") or "").split("__")[-1]
        action = (data.get("tool_input") or {}).get("action")
    except Exception:
        tool, action = "", None
    if tool and reads_only(tool):
        return
    what = " ".join(p for p in (tool or "an unreadable call", str(action or "")) if p)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": f"This writes to the backlog tool: {what}. It needs your approval; without it nothing is written.",
    }}))


if __name__ == "__main__":
    main()
