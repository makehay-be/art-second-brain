"""tool_names — recognise the tool of an MCP server, whatever the assistant calls it.

A guard hook gets one name and must find the tool in it:

    Claude Code         mcp__<server>__<tool>
    GitHub Copilot CLI  <server>-<tool>
    VS Code             mcp_<server, cut to 13 characters>_<tool>

Only the first form says where the server name ends. For the others every possible tool name is
a candidate, and a guard must lean to asking. A name in none of these forms is a built-in tool.
"""
from __future__ import annotations

import re

# verbs that make a call a write, wherever they stand in a name that cannot be split with certainty
WRITE_WORDS = {"create", "add", "update", "delete", "remove", "write", "move", "set", "post", "send", "respond",
               "rsvp", "accept", "decline", "cancel", "publish", "upsert", "edit", "patch", "insert", "import"}


def candidates(name: str) -> list[str]:
    """The names the tool can have, longest first. Empty: not a tool of an MCP server."""
    if name.startswith("mcp_route_"):  # VS Code: only starts a server and lists its tools
        return []
    if name.startswith("mcp__"):
        return [name.split("__")[-1]]
    if name.startswith("mcp_"):
        rest, separator = name[4:], "[_-]"
    elif "-" in name:
        rest, separator = name, "-"
    else:
        return []
    return [rest[m.end():] for m in re.finditer(separator, rest)]


def words(name: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[A-Za-z][a-z]*", name)}


def reads(name: str, reading) -> bool:
    """Is this surely a call that only reads? `reading` judges one tool name."""
    found = candidates(name)
    if not name.startswith("mcp__") and words(name) & WRITE_WORDS:
        return False
    return any(reading(tool) for tool in found)
