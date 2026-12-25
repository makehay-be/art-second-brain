"""Level 2 of asb-meetings: repeat detection and the stand-in note tool."""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_kit import MEETINGS, add_meetings, build_vault, mt

sys.path.insert(0, str(Path(__file__).resolve().parent / "standin"))
import notes_server  # noqa: E402

PROCESS = (MEETINGS / "skills" / "process" / "SKILL.md").read_text(encoding="utf-8")


class SeenTests(unittest.TestCase):
    def setUp(self):
        self.vault = build_vault([], {"modules": {"journal": True}})
        self.cfg = add_meetings(self.vault)

    def put(self, path: str, text: str) -> None:
        note = self.vault / path
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(text, encoding="utf-8")

    def test_finds_daily_and_meeting_notes(self):
        self.put("60_Journal/2027-03-15.md", "Attendees: A · Source: Notes meeting mtg-30 ([open](https://x/m/mtg-30))\n")
        self.put("30_Resources/Meetings/Meeting-2027-03-15-a.md", 'source: "Notes meeting mtg-30"\n')
        self.assertEqual(mt.seen(self.vault, self.cfg, "mtg-30"),
                         ["30_Resources/Meetings/Meeting-2027-03-15-a.md", "60_Journal/2027-03-15.md"])

    def test_a_longer_id_is_another_meeting(self):
        self.put("60_Journal/2027-03-15.md", "Source: Notes meeting mtg-301\nSource: Notes meeting x-mtg-30\n")
        self.assertEqual(mt.seen(self.vault, self.cfg, "mtg-30"), [])

    def test_cli(self):
        self.put("60_Journal/2027-03-15.md", "Source: Notes meeting mtg-30\n")
        def run(ref):
            return subprocess.run([sys.executable, str(MEETINGS / "scripts" / "meetings.py"), "seen", ref,
                                   "--vault", str(self.vault)], capture_output=True, text=True)
        self.assertEqual(json.loads(run("mtg-30").stdout), ["60_Journal/2027-03-15.md"])
        self.assertEqual(run("  ").returncode, 2)


class StandInTests(unittest.TestCase):
    TODAY = dt.date(2027, 3, 15)

    def test_search_hides_content_and_filters_on_date(self):
        rows = notes_server.call("search_meetings", {"from_date": "2027-03-15"}, self.TODAY)
        self.assertEqual([r["id"] for r in rows], ["mtg-7f3a91", "mtg-2c44d0"])
        self.assertNotIn("notes", rows[0])

    def test_one_meeting_has_no_transcript(self):
        row = notes_server.call("get_meeting_transcript", {"meeting_id": "mtg-2c44d0"}, self.TODAY)
        self.assertIsNone(row["transcript"])

    def test_speaks_mcp_and_logs_calls(self):
        calls = Path(tempfile.mkdtemp()) / "calls.json"
        message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": "get_meetings", "arguments": {"meeting_id": "mtg-7f3a91"}}}
        reply = notes_server.handle(message, calls)
        self.assertFalse(reply["result"]["isError"])
        self.assertEqual(json.loads(calls.read_text())[0]["tool"], "get_meetings")


class SkillTests(unittest.TestCase):
    def test_process_names_no_writing_tool(self):
        for name in ("update_summary", "create_meeting_note", "share_meeting", "update_private_notes"):
            self.assertNotIn(name, PROCESS)


if __name__ == "__main__":
    unittest.main()
