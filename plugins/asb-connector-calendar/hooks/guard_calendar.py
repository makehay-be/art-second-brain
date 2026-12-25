#!/usr/bin/env python3
"""Makes Claude Code ask the user before a calendar tool that can change something.

A tool whose name starts with a reading verb passes. Every other tool of a
server with "calendar" in its name asks, also one this script does not know.
"""
import json
import re
import sys

READS = re.compile(r"^(get|list|search|suggest|find|read|fetch|check|query|free)([_-]|[A-Z]|$)")


def decision(tool: str) -> dict | None:
    name = tool.split("__")[-1]
    if not tool.startswith("mcp__") or READS.match(name):
        return None
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "ask",
        "permissionDecisionReason": f"'{name}' can change your calendar."}}


if __name__ == "__main__":
    try:
        out = decision(str(json.load(sys.stdin).get("tool_name", "")))
        if out:
            print(json.dumps(out))
    except Exception:  # a broken hook must not block the session
        pass
