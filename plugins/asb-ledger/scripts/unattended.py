"""unattended — would GitHub Copilot answer a guard's question by itself?

In Autopilot, and with permissions that approve on their own, Copilot says yes to a hook that
asks. A guard must then refuse. A hook is not told the mode, so it is read from the session log
that Copilot keeps. That log is not a documented interface: when it cannot be read, the guard
asks as usual. Claude Code keeps no such log.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

SELF_APPROVING = {"allow-all", "assisted"}


def wait_for(log: Path, call: str) -> None:
    """Copilot writes its log a moment late: wait until this call is in it, two seconds at most."""
    if not call:
        time.sleep(0.5)
        return
    for _ in range(40):
        try:
            if f'"{call}"' in log.read_text(encoding="utf-8", errors="replace"):
                return
        except OSError:
            pass
        time.sleep(0.05)


def refusal(payload: dict) -> str:
    """Why a write must be refused in this session, or '' when a person can be asked."""
    session = str(payload.get("session_id") or payload.get("sessionId") or "")
    if str(payload.get("tool_name") or "").startswith("mcp__") or not re.fullmatch(r"[A-Za-z0-9_-]+", session):
        return ""
    home = Path(os.environ.get("COPILOT_HOME") or Path.home() / ".copilot")
    if not (home / "session-state").is_dir():
        return ""
    path = home / "session-state" / session / "events.jsonl"
    wait_for(path, str(payload.get("tool_use_id") or ""))
    mode = permissions = None
    try:
        with open(path, encoding="utf-8", errors="replace") as log:
            for line in log:
                if not any(key in line for key in ('"session.mode_changed"', '"session.permissions_changed"',
                                                   '"agentMode"', '"permissionMode"')):
                    continue
                try:
                    event = json.loads(line)
                    data, kind = event["data"], event["type"]
                    mode = (data.get("newMode") if kind == "session.mode_changed" else data.get("agentMode")) or mode
                    permissions = (data.get("mode") if kind == "session.permissions_changed"
                                   else data.get("permissionMode")) or permissions
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
    except OSError:
        return ""
    if mode != "autopilot" and permissions not in SELF_APPROVING:
        return ""
    how = "is in Autopilot" if mode == "autopilot" else "approves actions by itself"
    return (f"Nothing is written: this chat {how}, so nobody would be asked first. Set it to Interactive "
            "with manual permissions and try again. Reading still works.")
