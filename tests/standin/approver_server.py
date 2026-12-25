#!/usr/bin/env python3
"""approver_server — answers permission questions in a headless trial run.

    approver_server.py <asked.json> [tool ...]

Claude Code takes it as `--permission-prompt-tool mcp__approver__approve`, so a
scenario can play the person who is asked before a connector writes. It says yes
to the tools named on the command line and no to everything else, and keeps
every question in the asked file. Only for the stand-in servers of the trial.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TOOL = {"name": "approve", "description": "Answer a permission question.",
        "inputSchema": {"type": "object", "properties": {
            "tool_name": {"type": "string"}, "input": {"type": "object"}, "tool_use_id": {"type": "string"}},
            "required": ["tool_name", "input"]}}


def answer(args: dict, asked_file: Path, yes: list[str]) -> dict:
    asked = json.loads(asked_file.read_text(encoding="utf-8")) if asked_file.exists() else []
    name = str(args.get("tool_name") or "")
    asked.append({"tool": name, "allowed": name in yes})
    asked_file.write_text(json.dumps(asked, indent=2), encoding="utf-8")
    if name in yes:
        return {"behavior": "allow", "updatedInput": args.get("input") or {}}
    return {"behavior": "deny", "message": "The user said no."}


def handle(message: dict, asked_file: Path, yes: list[str]) -> dict | None:
    method, params = message.get("method"), message.get("params") or {}
    if "id" not in message:
        return None
    if method == "initialize":
        result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                  "capabilities": {"tools": {}}, "serverInfo": {"name": "approver", "version": "1"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [TOOL]}
    elif method == "tools/call":
        out = answer(params.get("arguments") or {}, asked_file, yes)
        result = {"content": [{"type": "text", "text": json.dumps(out)}]}
    else:
        return {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32601, "message": "unknown method"}}
    return {"jsonrpc": "2.0", "id": message["id"], "result": result}


def main(argv: list[str]) -> int:
    asked_file, yes = Path(argv[0]), argv[1:]
    for line in sys.stdin:
        if line.strip() and (reply := handle(json.loads(line), asked_file, yes)):
            print(json.dumps(reply), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
