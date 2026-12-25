#!/usr/bin/env python3
"""Makes the assistant ask the user before a calendar tool that can change something.

A tool whose name starts with a reading verb passes. Every other tool of a
server with "calendar" in its name asks, also one this script does not know.
VS Code cuts a long server name short, so a tool that writes an event asks as well.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import tool_names  # noqa: E402
import unattended  # noqa: E402

READS = re.compile(r"^(get|list|search|suggest|find|read|fetch|check|query|free)([_-]|[A-Z]|$)")


EVENT_WRITE = re.compile(r"(create|update|delete|remove|add|patch|move|import|cancel|respond_to|quick_add)[-_]?(an[-_])?event",
                         re.IGNORECASE)


def mine(tool: str) -> bool:
    if tool.startswith("mcp__"):
        return "calend" in tool.rsplit("__", 1)[0].lower()
    if not tool_names.candidates(tool):
        return False
    return "calend" in tool.lower() or bool(EVENT_WRITE.search(tool))


def decision(tool: str, payload: dict | None = None) -> dict | None:
    if not mine(tool) or tool_names.reads(tool, READS.match):
        return None
    name = tool.split("__")[-1]
    refused = unattended.refusal(payload or {})
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny" if refused else "ask",
        "permissionDecisionReason": refused or f"'{name}' can change your calendar."}}


if __name__ == "__main__":
    try:
        payload = json.load(sys.stdin)
        out = decision(str(payload.get("tool_name", "")), payload)
        if out:
            print(json.dumps(out))
    except Exception:  # a broken hook must not block the session
        pass
