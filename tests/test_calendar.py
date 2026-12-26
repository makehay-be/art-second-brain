"""Tests for the calendar connector. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
import zoneinfo
from pathlib import Path

from test_kit import LEFTOVER, PLUGINS, add_journal, all_text, build_vault, kc, sc

PLUGIN = PLUGINS / "asb-connector-calendar"
sys.path.insert(0, str(PLUGIN / "scripts"))
sys.path.insert(0, str(PLUGIN / "hooks"))
import agenda as ag  # noqa: E402
import journal as jn  # noqa: E402
import guard_calendar as guard  # noqa: E402
import write_log as wl  # noqa: E402

MONDAY = dt.date(2027, 3, 15)
BRUSSELS = zoneinfo.ZoneInfo("Europe/Brussels")


def ics(*events: str) -> str:
    body = "".join(f"BEGIN:VEVENT\r\n{e.strip()}\r\nEND:VEVENT\r\n" for e in events)
    return f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\n{body}END:VCALENDAR\r\n"


def add_calendar(vault: Path, zone: str = "Europe/Brussels") -> kc.Config:
    note = kc.find_config(vault)
    raw = kc.extract_block(note.read_text(encoding="utf-8"))
    kc.add_to_raw(raw, module="connector-calendar")
    kc.write_raw(note, raw)
    cfg = kc.load(vault)
    sc.apply(vault, sc.collect(cfg, PLUGIN / "assets" / "vault", []))
    settings = vault / "90_Meta" / "Calendar-settings.md"
    settings.write_text(settings.read_text(encoding="utf-8").replace("| Time zone |  |", f"| Time zone | {zone} |"),
                        encoding="utf-8")
    return cfg


class IcsTests(unittest.TestCase):
    def read(self, day: dt.date, *events: str, local=BRUSSELS):
        path = Path(tempfile.mkdtemp()) / "c.ics"
        path.write_text(ics(*events), encoding="utf-8", newline="")
        found, problems = ag.read_ics([path], day, local)
        rows = sorted((e["title"], "all day" if e["all_day"] else f"{e['start']:%H:%M}-{e['end']:%H:%M}")
                      for e in found)
        return rows, problems

    def test_zones_folding_and_text(self):
        rows, problems = self.read(
            MONDAY,
            "UID:1\r\nSUMMARY:Sync\\, weekly [x] #1\r\nDTSTART:20270315T090000Z\r\nDTEND:20270315T093000Z",
            "UID:2\r\nSUMMARY:Outlook zo\r\n ne\r\nDTSTART;TZID=\"Eastern Standard Time\":20270315T090000\r\n"
            "DURATION:PT1H30M",
            "UID:3\r\nSUMMARY:Floating\r\nDTSTART:20270315T080000\r\nDTEND:20270315T083000\r\n"
            "BEGIN:VALARM\r\nSUMMARY:Alarm\r\nEND:VALARM",
            "UID:4\r\nSUMMARY:Gone\r\nDTSTART:20270315T080000Z\r\nSTATUS:CANCELLED",
            "UID:5\r\nSUMMARY:Holiday\r\nDTSTART;VALUE=DATE:20270315\r\nDTEND;VALUE=DATE:20270316",
            "UID:6\r\nSUMMARY:Yesterday\r\nDTSTART;VALUE=DATE:20270314",
        )
        # On 15 March 2027 New York is already on summer time and Brussels is not.
        self.assertEqual(rows, [("Floating", "08:00-08:30"), ("Holiday", "all day"),
                                ("Outlook zone", "14:00-15:30"), ("Sync, weekly x 1", "10:00-10:30")])
        self.assertEqual(problems, [])

    def test_recurring(self):
        weekly = ("UID:w\r\nSUMMARY:Stand-up\r\nDTSTART;TZID=Europe/Brussels:20270301T093000\r\n"
                  "DTEND;TZID=Europe/Brussels:20270301T094500\r\nRRULE:FREQ=WEEKLY;BYDAY=MO,WE\r\n"
                  "EXDATE;TZID=Europe/Brussels:20270310T093000")
        moved = ("UID:w\r\nSUMMARY:Stand-up late\r\nRECURRENCE-ID;TZID=Europe/Brussels:20270315T093000\r\n"
                 "DTSTART;TZID=Europe/Brussels:20270316T110000\r\nDTEND;TZID=Europe/Brussels:20270316T111500")
        standup = [("Stand-up", "09:30-09:45")]
        self.assertEqual(self.read(dt.date(2027, 3, 8), weekly, moved)[0], standup)
        self.assertEqual(self.read(dt.date(2027, 3, 10), weekly, moved)[0], [])
        self.assertEqual(self.read(MONDAY, weekly, moved)[0], [])
        self.assertEqual(self.read(dt.date(2027, 3, 16), weekly, moved)[0], [("Stand-up late", "11:00-11:15")])
        # Summer time: the wall-clock time stays.
        self.assertEqual(self.read(dt.date(2027, 4, 5), weekly, moved)[0], standup)

    def test_rules(self):
        def days(rule: str, start: str, until: dt.date = dt.date(2027, 6, 30)) -> list[str]:
            first = dt.datetime.strptime(start, "%Y%m%d").date()
            return [f"{d:%m-%d}" for d in ag.occurrences(first, ag.parse_rule(rule), dt.date(2027, 1, 1), until)]

        self.assertEqual(days("FREQ=DAILY;COUNT=3", "20270315"), ["03-15", "03-16", "03-17"])
        self.assertEqual(days("FREQ=WEEKLY;INTERVAL=2;UNTIL=20270412", "20270315"), ["03-15", "03-29", "04-12"])
        self.assertEqual(days("FREQ=MONTHLY;BYDAY=2TU;COUNT=3", "20270309"), ["03-09", "04-13", "05-11"])
        self.assertEqual(days("FREQ=MONTHLY;BYDAY=MO,TU,WE,TH,FR;BYSETPOS=-1;COUNT=3", "20270331"),
                         ["03-31", "04-30", "05-31"])
        self.assertEqual(days("FREQ=MONTHLY;COUNT=3", "20270131"), ["01-31", "03-31", "05-31"])
        self.assertEqual(days("FREQ=YEARLY", "20200315"), ["03-15"])

    def test_unsupported_rule_is_reported(self):
        rows, problems = self.read(
            MONDAY, "UID:x\r\nSUMMARY:Odd\r\nDTSTART:20270315T100000Z\r\nRRULE:FREQ=YEARLY;BYWEEKNO=11",
            "UID:y\r\nSUMMARY:Zone\r\nDTSTART;TZID=Nowhere:20270315T100000")
        self.assertEqual([r[0] for r in rows], ["Zone"])
        self.assertIn("'Odd' repeats in a way", problems[0])
        self.assertIn("unknown time zone 'Nowhere'", problems[1])

    def test_not_a_calendar(self):
        path = Path(tempfile.mkdtemp()) / "c.ics"
        path.write_text("hello", encoding="utf-8")
        with self.assertRaisesRegex(kc.ContractError, "not a calendar file"):
            ag.read_ics([path], MONDAY, BRUSSELS)


EVENTS = [
    {"title": "Review", "start": "2027-03-15T14:00:00+01:00", "end": "2027-03-15T15:00:00+01:00",
     "attendees": ["Alex", "Sam"]},
    {"title": "Sync", "start": "2027-03-15T09:00:00Z", "end": "2027-03-15T10:00:00Z"},
    {"title": "Doctor", "start": "2027-03-15T12:00:00+01:00", "end": "2027-03-15T13:00:00+01:00", "private": True},
    {"title": "Reminder", "start": "2027-03-15T16:00:00+01:00", "end": "2027-03-15T16:30:00+01:00", "busy": False},
    {"title": "Fair", "start": "2027-03-15"},
]


class DayTests(unittest.TestCase):
    def setUp(self):
        self.vault = build_vault(["po"])
        add_journal(self.vault)
        self.cfg = add_calendar(self.vault)
        self.source = self.vault / "events.json"
        self.source.write_text(json.dumps(EVENTS), encoding="utf-8")

    def cli(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(PLUGIN / "scripts" / "agenda.py"), *map(str, args),
                               "--vault", str(self.vault)], capture_output=True, text=True)

    def test_scaffold(self):
        self.assertIsNone(LEFTOVER.search(all_text(self.vault)))
        rows = sc.plan(self.vault, sc.collect(self.cfg, PLUGIN / "assets" / "vault", []))
        self.assertEqual([r["action"] for r in rows], ["keep-differs"])  # the zone set by the user

    def test_day_and_free_slots(self):
        view, _ = ag.day_view(self.vault, self.cfg, MONDAY, [], self.source)
        self.assertEqual([(e["n"], e["title"], e["start"]) for e in view["events"]],
                         [(1, "Fair", None), (2, "Sync", "10:00"), (3, "Doctor", "12:00"),
                          (4, "Review", "14:00"), (5, "Reminder", "16:00")])
        self.assertEqual([(s["start"], s["end"]) for s in view["free"]],
                         [("09:00", "10:00"), ("11:00", "12:00"), ("13:00", "14:00"), ("15:00", "17:00")])

    def test_private_titles_are_not_printed(self):
        out = self.cli("day", "--date", MONDAY, "--json", "events.json").stdout
        self.assertNotIn("Doctor", out)
        self.assertEqual(json.loads(out)["events"][2]["title"], "(private)")
        r = self.cli("add", "--date", MONDAY, "--json", "events.json", "--only", "3")
        self.assertEqual(json.loads(r.stdout)["added"], ["### 12:00-13:00 Doctor"])

    def test_add(self):
        r = self.cli("add", "--date", MONDAY, "--json", "events.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["added"],
                         ["### 10:00-11:00 Sync", "### 14:00-15:00 Review", "### 16:00-16:30 Reminder"])
        self.assertEqual(out["left_out"], ["Fair", "(private)"])
        note = self.vault / out["note"]
        self.assertFalse(note.exists(), "a preview writes nothing")
        self.cli("add", "--date", MONDAY, "--json", "events.json", "--only", "4", "--write")
        r = self.cli("add", "--date", MONDAY, "--json", "events.json", "--write")
        out = json.loads(r.stdout)
        self.assertEqual((out["added"], out["kept"]),
                         (["### 10:00-11:00 Sync", "### 16:00-16:30 Reminder"], ["### 14:00-15:00 Review"]))
        text = note.read_text(encoding="utf-8")
        self.assertIn("## Meetings\n\n### 10:00-11:00 Sync\n\n### 14:00-15:00 Review\n\nAttendees: Alex, Sam\n\n"
                      "### 16:00-16:30 Reminder\n\n## Reflections", text)
        self.assertNotIn("Doctor", text)
        self.assertEqual(json.loads(self.cli("add", "--date", MONDAY, "--json", "events.json",
                                             "--write").stdout)["added"], [])
        self.assertEqual(note.read_text(encoding="utf-8"), text)
        self.assertEqual(self.cli("add", "--date", MONDAY, "--json", "events.json", "--only", "9").returncode, 2)

    def test_add_in_a_note_without_the_headings(self):
        new, added, _ = ag.add_headings("# Day\n\ntext\n", [{"start": "10:00", "end": "10:00", "title": "A", "attendees": []}])
        self.assertEqual(new, "# Day\n\ntext\n\n## Meetings\n\n### 10:00 A\n")
        self.assertEqual(added, ["### 10:00 A"])

    def test_a_heading_is_never_renamed(self):
        for there in ("### 10:00 sync", "### 10:00-10:30 Sync", "### 10:00 \u2013 12:00 Sync"):
            with self.subTest(there=there):
                text = f"## Meetings\n\n{there}\n"
                new, added, kept = ag.add_headings(text, [{"start": "10:00", "end": "11:00", "title": "Sync",
                                                           "attendees": []}])
                self.assertEqual((new, added, kept), (text, [], [there]))

    def test_bookings_take_time_with_the_time_module(self):
        note = self.vault / jn.new_note(self.vault, self.cfg, MONDAY, False)["path"]
        note.write_text("## Time\n\n- 09:00-09:45 Mail [for:: [[Overhead]]]\n- 1h Reading [for:: [[Overhead]]]\n",
                        encoding="utf-8")
        free = lambda view: [(s["start"], s["end"]) for s in view["free"]]  # noqa: E731
        view, _ = ag.day_view(self.vault, self.cfg, MONDAY, [], self.source)
        self.assertEqual((free(view)[0], "booked" in view), (("09:00", "10:00"), False))
        config = kc.find_config(self.vault)
        raw = kc.extract_block(config.read_text(encoding="utf-8"))
        kc.add_to_raw(raw, module="time")
        kc.write_raw(config, raw)
        view, _ = ag.day_view(self.vault, kc.load(self.vault), MONDAY, [], self.source)
        self.assertEqual(free(view)[0], ("11:00", "12:00"))  # 09:45-10:00 is shorter than a slot
        self.assertEqual(view["booked"], [{"start": "09:00", "end": "09:45", "text": "Mail"}])
        self.assertIn("1 booking(s) without a start and end", view["problems"][-1])

    def test_files_and_journal_off(self):
        (self.vault / "00_Inbox" / "capture" / "work.ics").write_text(ics(), encoding="utf-8")
        self.assertEqual([r["path"] for r in json.loads(self.cli("files").stdout)], ["00_Inbox/capture/work.ics"])
        vault = build_vault([])
        cfg = add_calendar(vault)
        with self.assertRaisesRegex(kc.ContractError, "only shown"):
            ag.add(vault, cfg, MONDAY, [], None, True)

    def test_log(self):
        now = dt.datetime(2027, 3, 15, 8, 30)
        for action in ("created a block", "created\nanother"):
            note = wl.append(self.vault, self.cfg, "calendar", action, now)
        text = note.read_text(encoding="utf-8")
        self.assertIn("- 2027-03-15 08:30 · calendar · created a block\n"
                      "- 2027-03-15 08:30 · calendar · created another\n", text)
        self.assertEqual(text.count("# Connector log"), 1)
        self.assertIn("status: active\ncreated: 2027-03-15\nupdated: 2027-03-15\n", text)
        wl.append(self.vault, self.cfg, "calendar", "later", dt.datetime(2027, 3, 16, 9))
        self.assertIn("\nupdated: 2027-03-16\n", note.read_text(encoding="utf-8"))


class GuardTests(unittest.TestCase):
    def test_asks_before_a_write(self):
        server = "mcp__claude_ai_Google_Calendar__"
        for tool in ("create_event", "update_event", "delete_event", "respond_to_event", "quick_add", "create-event"):
            with self.subTest(tool=tool):
                self.assertEqual(guard.decision(server + tool)["hookSpecificOutput"]["permissionDecision"], "ask")
        for tool in ("list_events", "get_event", "search_events", "suggest_time", "list-calendars", "freeBusy"):
            with self.subTest(tool=tool):
                self.assertIsNone(guard.decision(server + tool))


class StandInTests(unittest.TestCase):
    SERVER = Path(__file__).resolve().parent / "standin" / "calendar_server.py"

    def test_protocol_and_file(self):
        state = Path(tempfile.mkdtemp()) / "state.json"
        calls = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                 {"jsonrpc": "2.0", "method": "notifications/initialized"},
                 {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                     "name": "create_event", "arguments": {"title": "Focus", "start": "2027-03-15T14:00:00+01:00",
                                                           "end": "2027-03-15T15:00:00+01:00"}}},
                 {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                  "params": {"name": "list_events", "arguments": {"date": "2027-03-15"}}}]
        r = subprocess.run([sys.executable, str(self.SERVER), str(state)], capture_output=True, text=True,
                           input="".join(json.dumps(c) + "\n" for c in calls))
        replies = [json.loads(line) for line in r.stdout.splitlines()]
        self.assertEqual([x["id"] for x in replies], [1, 2, 3])
        rows = json.loads(replies[2]["result"]["content"][0]["text"])
        self.assertEqual(rows[-1]["title"], "Focus")
        path = state.with_name("t.ics")
        path.write_bytes(subprocess.run([sys.executable, str(self.SERVER), "--ics"], capture_output=True).stdout)
        found, problems = ag.read_ics([path], dt.date.today(), None)
        self.assertEqual((len(found), problems), (4, []))


if __name__ == "__main__":
    unittest.main()
