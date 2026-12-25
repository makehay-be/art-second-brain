"""The guards must hold whatever an assistant calls a tool of an MCP server."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGINS = Path(__file__).resolve().parent.parent / "plugins"
GUARDS = {"calendar": "guard_calendar.py", "ado": "guard_ado_writes.py", "confluence": "guard_confluence_writes.py"}

# (guard, tool name as the assistant passes it, expected decision: "" lets the guard stay out of the way)
CASES = [
    ("calendar", "mcp__claude_ai_Google_Calendar__create_event", "ask"),
    ("calendar", "calendar-create_event", "ask"),
    ("calendar", "google-calendar-delete-event", "ask"),
    ("calendar", "calendar-rsvp", "ask"),
    ("calendar", "calendar-delete-list", "ask"),
    ("calendar", "mcp_google_calend_update_event", "ask"),
    ("calendar", "mcp_claude_ai_goo_create_event", "ask"),  # server name cut by VS Code
    ("calendar", "calendar-list_events", ""),
    ("calendar", "google-calendar-list-events", ""),
    ("calendar", "mcp_google_calend_search_events", ""),
    ("calendar", "read_file", ""),
    ("calendar", "mcp_route_calendar_f595667", ""),
    ("confluence", "mcp_route_confluence_0a1b2c3", ""),
    ("calendar", "mail-send_message", ""),
    ("ado", "ado-wit_work_item_write", "ask"),
    ("ado", "my-server-wiki_upsert_page", "ask"),
    ("ado", "mcp_ado_wit_add_work_item_comment", "ask"),
    ("ado", "mcp_ado_wit_link_work", "ask"),
    ("ado", "mcp_work_wit_work_item", ""),  # the server name is not taken for the tool
    ("ado", "ado-wit_work_item", ""),
    ("ado", "mcp_ado_wit_get_work_item", ""),
    ("ado", "read_file", ""),
    ("ado", "run_in_terminal", ""),
    ("confluence", "atlassian-createConfluencePage", "ask"),
    ("confluence", "mcp_atlassian_confluence_create_page", "ask"),
    ("confluence", "mcp_atlassian_executeWrite", "ask"),
    ("confluence", "mcp_atlassian_confluence_delete_page_from_list", "ask"),
    ("confluence", "atlassian-getConfluencePage", ""),
    ("confluence", "mcp_atlassian_confluence_get_page", ""),
    ("confluence", "create_file", ""),
    ("confluence", "mail-send_message", ""),
]


class ToolNameTests(unittest.TestCase):
    def run_guard(self, guard: str, tool: str) -> str:
        script = PLUGINS / f"asb-connector-{guard}" / "hooks" / GUARDS[guard]
        r = subprocess.run([sys.executable, str(script)], input=json.dumps({"tool_name": tool, "tool_input": {}}),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else ""

    def test_decisions(self):
        for guard, tool, expected in CASES:
            with self.subTest(guard=guard, tool=tool):
                self.assertEqual(self.run_guard(guard, tool), expected)

    def test_matchers_let_every_guarded_name_through(self):
        for guard, tool, expected in CASES:
            hooks = json.loads((PLUGINS / f"asb-connector-{guard}" / "hooks" / "hooks.json").read_text("utf-8"))
            matcher = hooks["hooks"]["PreToolUse"][0]["matcher"]
            if expected:
                with self.subTest(guard=guard, tool=tool):
                    # Copilot CLI anchors the pattern at both ends
                    self.assertTrue(re.fullmatch(matcher, tool))


class UnattendedTests(unittest.TestCase):
    """Copilot answers a question itself in Autopilot, so a guard refuses there."""

    def decide(self, guard: str, tool: str, events: list[dict]) -> str:
        with tempfile.TemporaryDirectory() as home:
            log = Path(home, "session-state", "s1", "events.jsonl")
            log.parent.mkdir(parents=True)
            log.write_text("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events), encoding="utf-8")
            script = PLUGINS / f"asb-connector-{guard}" / "hooks" / GUARDS[guard]
            r = subprocess.run([sys.executable, str(script)], env={**os.environ, "COPILOT_HOME": home},
                               input=json.dumps({"session_id": "s1", "tool_name": tool, "tool_input": {}}),
                               capture_output=True, text=True)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else ""

    def test_modes(self):
        def mode(new):
            return {"type": "session.mode_changed", "data": {"newMode": new}}
        allow = {"type": "session.permissions_changed", "data": {"mode": "allow-all"}}
        for events, expected in (([], "ask"), ([mode("autopilot")], "deny"), ([mode("plan")], "ask"),
                                 ([mode("autopilot"), mode("interactive")], "ask"), ([allow], "deny"),
                                 ([{"type": "user.message", "data": {"agentMode": "autopilot"}}], "deny"),
                                 ([{"type": "tool.result", "data": {"content": '"agentMode":"autopilot"'}}], "ask")):
            for guard, tool in (("calendar", "calendar-create_event"), ("ado", "ado-wit_work_item_write"),
                                ("confluence", "wiki-createConfluenceContent")):
                with self.subTest(guard=guard, events=events):
                    self.assertEqual(self.decide(guard, tool, events), expected)
        self.assertEqual(self.decide("calendar", "calendar-list_events", [mode("autopilot")]), "")


if __name__ == "__main__":
    unittest.main()
