"""Tests for the ART second brain plugins. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
import kit_contract as kc  # noqa: E402
import scaffold as sc  # noqa: E402

PLUGINS = ROOT / "plugins"
CORE = PLUGINS / "asb-core" / "assets" / "vault"
ROLE_ASSETS = {
    r: (PLUGINS / f"asb-role-{r}" / "assets" / "vault", PLUGINS / f"asb-role-{r}" / "assets" / "vault-both-roles")
    for r in ("architect", "po")
}
LEFTOVER = re.compile(r"\{\{kit:|<!--(end)?if:")


def build_vault(roles: list[str], raw_patch: dict | None = None) -> Path:
    vault = Path(tempfile.mkdtemp())
    sc.init(vault, roles, None, {"dataview": True})
    if raw_patch:
        note = kc.find_config(vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        for k, v in raw_patch.items():
            raw[k].update(v) if isinstance(v, dict) else raw.__setitem__(k, v)
        kc.write_raw(note, raw)
    cfg = kc.load(vault)
    sc.apply(vault, sc.collect(cfg, CORE, []))
    for r in roles:
        main, both = ROLE_ASSETS[r]
        sc.apply(vault, sc.collect(cfg, main, [("both-roles", both)]))
    return vault


def all_text(vault: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in vault.rglob("*.md"))


class ContractTests(unittest.TestCase):
    def test_defaults_validate(self):
        cfg = kc.validate(kc.default_raw(["architect"]))
        self.assertEqual(cfg.roles, ["architect"])
        self.assertFalse(any(cfg.modules.values()))

    def test_missing_config_points_to_setup(self):
        with self.assertRaisesRegex(kc.ContractError, "asb-core:setup"):
            kc.load(Path(tempfile.mkdtemp()))

    def test_invalid_json_is_loud(self):
        with self.assertRaisesRegex(kc.ContractError, "not valid JSON"):
            kc.extract_block("```kit-config\n{not json}\n```\n")

    def test_rule_violations(self):
        cases = [
            ({"roles": ["tester"]}, "roles must be"),
            ({"modules": {"time": True}}, "requires module 'journal'"),
            ({"modules": {"teleport": True}}, "unknown module"),
            ({"levels": {"ado": 4}}, "requires module 'server'"),
            ({"levels": {"ado": 9}}, "must be one of"),
        ]
        for patch, msg in cases:
            raw = kc.default_raw()
            for k, v in patch.items():
                raw[k] = {**raw[k], **v} if isinstance(raw[k], dict) else v
            with self.subTest(patch=patch), self.assertRaisesRegex(kc.ContractError, msg):
                kc.validate(raw)

    def test_cli_check_role_and_enable(self):
        vault = build_vault([])
        script = str(ROOT / "shared" / "scripts" / "kit_contract.py")
        r = subprocess.run([sys.executable, script, "check", "--role", "po", "--vault", str(vault)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("asb-role-po:setup", r.stderr)
        r = subprocess.run([sys.executable, script, "enable", "--role", "po", "--vault", str(vault)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["roles"], ["po"])


    def test_enable_sets_the_date_of_the_configuration(self):
        vault = build_vault([])
        note = kc.find_config(vault)
        old = re.sub(r"^updated: .*$", "updated: 2000-01-01", note.read_text(), flags=re.M)
        note.write_text(old)
        script = str(ROOT / "shared" / "scripts" / "kit_contract.py")
        enable = [sys.executable, script, "enable", "--role", "po", "--vault", str(vault)]
        subprocess.run(enable, capture_output=True, check=True)
        new = note.read_text()
        self.assertIn(f"updated: {date.today().isoformat()}", new)
        note.write_text(new.replace(f"updated: {date.today().isoformat()}", "updated: 2000-01-01"))
        subprocess.run(enable, capture_output=True, check=True)
        self.assertIn("updated: 2000-01-01", note.read_text(), "nothing changed, so the date stays")

    def test_role_check_needs_the_role_setup(self):
        script = str(ROOT / "shared" / "scripts" / "kit_contract.py")
        for role in ("architect", "po"):
            with self.subTest(role=role):
                check = [sys.executable, script, "check", "--role", role, "--vault"]
                vault = Path(tempfile.mkdtemp())
                sc.init(vault, [role], None, {})
                sc.apply(vault, sc.collect(kc.load(vault), CORE, []))
                r = subprocess.run([*check, str(vault)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2)
                self.assertIn(f"asb-role-{role}:setup", r.stderr)
                r = subprocess.run([*check, str(build_vault([role]))], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)


class ScaffoldTests(unittest.TestCase):
    COMBOS = {"core-only": [], "core-architect": ["architect"], "core-po": ["po"], "core-both": ["architect", "po"]}

    def test_combinations(self):
        for name, roles in self.COMBOS.items():
            with self.subTest(combo=name):
                vault = build_vault(roles)
                text = all_text(vault)
                self.assertIsNone(LEFTOVER.search(text), "unrendered placeholder")
                self.assertTrue((vault / "00_Inbox" / "capture").is_dir())
                self.assertEqual((vault / "20_Areas" / "Architect").is_dir(), "architect" in roles)
                self.assertEqual((vault / "30_Resources" / "RCDA" / "RCDA.md").is_file(), "architect" in roles)
                self.assertEqual((vault / "20_Areas" / "Product-Owner").is_dir(), "po" in roles)
                self.assertEqual((vault / "20_Areas" / "Shared").is_dir(), len(roles) == 2)
                conv = (vault / "90_Meta" / "Conventions.md").read_text(encoding="utf-8")
                self.assertEqual("`adr`" in conv, "architect" in roles)
                self.assertEqual("`pi-objective`" in conv, "po" in roles)
                self.assertRegex(conv, r"`\n  - `", "type list must end its line before the sub-bullets")

    def test_plan_previews_without_writing(self):
        script = str(ROOT / "shared" / "scripts" / "scaffold.py")

        def plan(vault, assets, *extra):
            r = subprocess.run([sys.executable, script, "plan", "--vault", str(vault), "--assets", str(assets), *extra],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return {row["path"]: row["action"] for row in json.loads(r.stdout)}

        def snapshot(vault):
            return {p: p.read_bytes() for p in vault.rglob("*") if p.is_file()}

        empty = Path(tempfile.mkdtemp())
        rows = plan(empty, CORE, "--roles", "po")
        self.assertEqual(rows["90_Meta/Kit-Config.md"], "create")
        self.assertEqual(rows["Home.md"], "create")
        self.assertEqual(list(empty.iterdir()), [])

        vault = build_vault(["po"])
        before = snapshot(vault)
        main, both = ROLE_ASSETS["architect"]
        rows = plan(vault, main, "--roles", "architect", "--assets-if", f"both-roles={both}")
        self.assertEqual(rows["90_Meta/Kit-Config.md"], "update")
        self.assertEqual(rows["20_Areas/Shared/Shared.md"], "create")
        journal = PLUGINS / "asb-journal" / "assets" / "vault"
        rows = plan(vault, journal, "--module", "journal")
        self.assertEqual(rows["90_Meta/Kit-Config.md"], "update")
        self.assertEqual(rows["90_Meta/Journal-conventions.md"], "create")
        self.assertEqual(snapshot(vault), before)

    def test_idempotent(self):
        vault = build_vault(["architect", "po"])
        cfg = kc.load(vault)
        rows = sc.plan(vault, sc.collect(cfg, CORE, []))
        self.assertTrue(all(r["action"] == "keep" for r in rows), rows)

    def test_never_overwrites(self):
        vault = build_vault([])
        home = vault / "Home.md"
        home.write_text("mine", encoding="utf-8")
        cfg = kc.load(vault)
        rows = sc.apply(vault, sc.collect(cfg, CORE, []))
        self.assertEqual(home.read_text(encoding="utf-8"), "mine")
        self.assertIn({"path": "Home.md", "action": "keep-differs"}, rows)

    def test_field_and_value_mapping(self):
        vault = build_vault(["architect", "po"], {
            "fields": {"role": "rol"},
            "values": {"role": {"architect": "architect", "po": "po", "shared": "gedeeld", "overhead": "overhead"}},
        })
        shared = (vault / "20_Areas" / "Shared" / "Shared.md").read_text(encoding="utf-8")
        self.assertIn("rol: gedeeld", shared)
        self.assertNotIn("role:", shared)

    def test_custom_folders(self):
        vault = Path(tempfile.mkdtemp())
        sc.init(vault, [], {"inbox": "Inbox", "meta": "System"}, {})
        cfg = kc.load(vault)
        sc.apply(vault, sc.collect(cfg, CORE, []))
        self.assertTrue((vault / "Inbox" / "Inbox.md").is_file())
        self.assertTrue((vault / "System" / "Kit-Config.md").is_file())

    def test_disabled_modules_stay_invisible(self):
        vault = build_vault(["architect", "po"])
        text = "\n".join(p.read_text(encoding="utf-8") for p in vault.rglob("*.md") if p.name != kc.CONFIG_NOTE)
        for token in ("60_Journal", "daily note", "ledger", "timesheet", "Meeting-", "Time-plan"):
            self.assertNotIn(token, text, f"reference to a disabled module: {token}")

    def test_no_dataview_without_dataview(self):
        vault = Path(tempfile.mkdtemp())
        sc.init(vault, ["po"], None, {})
        cfg = kc.load(vault)
        sc.apply(vault, sc.collect(cfg, CORE, []))
        self.assertNotIn("```dataview", all_text(vault))


JOURNAL = PLUGINS / "asb-journal"
sys.path.insert(0, str(JOURNAL / "scripts"))
import datetime as dt  # noqa: E402
import journal as jn  # noqa: E402


def add_journal(vault: Path) -> None:
    r = subprocess.run([sys.executable, str(ROOT / "shared" / "scripts" / "kit_contract.py"),
                        "enable", "--module", "journal", "--vault", str(vault)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    sc.apply(vault, sc.collect(kc.load(vault), JOURNAL / "assets" / "vault", []))


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.vault = build_vault(["po"])
        add_journal(self.vault)
        self.cfg = kc.load(self.vault)

    def test_scaffold(self):
        self.assertIsNone(LEFTOVER.search(all_text(self.vault)))
        rows = sc.plan(self.vault, sc.collect(self.cfg, JOURNAL / "assets" / "vault", []))
        self.assertTrue(all(r["action"] == "keep" for r in rows), rows)
        for name in ("_tmpl-daily.md", "_tmpl-weekly.md"):
            text = (self.vault / "90_Meta" / "Templates" / name).read_text(encoding="utf-8")
            for word in ("ledger", "timesheet"):
                self.assertNotIn(word, text)

    def test_core_after_enable_mentions_journal(self):
        vault = build_vault([], {"modules": {"journal": True}})
        self.assertIn("[[60_Journal]]", (vault / "Home.md").read_text(encoding="utf-8"))
        conv = (vault / "90_Meta" / "Conventions.md").read_text(encoding="utf-8")
        self.assertIn("`weekly`", conv)
        self.assertIn("`YYYY-Www` (ISO week)", conv)

    def test_old_config_stays_valid_and_can_enable(self):
        raw = kc.default_raw()
        for v in ("daily", "weekly"):
            del raw["values"]["type"][v]
        kc.validate(raw)
        raw["modules"]["journal"] = True
        with self.assertRaisesRegex(kc.ContractError, "daily"):
            kc.validate(raw)
        vault = build_vault([])
        note = kc.find_config(vault)
        old = kc.extract_block(note.read_text(encoding="utf-8"))
        for v in ("daily", "weekly"):
            del old["values"]["type"][v]
        kc.write_raw(note, old)
        add_journal(vault)
        self.assertEqual(kc.load(vault).value("type", "daily"), "daily")

    def test_new_notes_and_iso_year(self):
        day = dt.date(2027, 1, 1)
        row = jn.new_note(self.vault, self.cfg, day, False)
        self.assertEqual(row, {"path": "60_Journal/2027/2027-01/2027-01-01.md", "action": "create"})
        text = (self.vault / row["path"]).read_text(encoding="utf-8")
        self.assertIn("week: 2026-W53", text)
        self.assertNotIn("{{", text)
        self.assertIn(f"created: {dt.date.today().isoformat()}", text)
        self.assertIn(f"updated: {dt.date.today().isoformat()}", text)
        self.assertIn("date: 2027-01-01", text)
        self.assertEqual(jn.new_note(self.vault, self.cfg, day, False)["action"], "keep")
        weekly = jn.new_note(self.vault, self.cfg, day, True)
        self.assertEqual(weekly["path"], "60_Journal/2026/2026-W53.md")
        self.assertIn("date: 2026-12-28", (self.vault / weekly["path"]).read_text(encoding="utf-8"))

    def test_collect(self):
        old = self.vault / jn.new_note(self.vault, self.cfg, dt.date(2027, 3, 1), False)["path"]
        old.write_text("- [ ] #A old action\n- [x] #A done\n- [-] #A cancelled\n- #R old risk\n", encoding="utf-8")
        new = self.vault / jn.new_note(self.vault, self.cfg, dt.date(2027, 3, 10), False)["path"]
        new.write_text("- #D choose x\n- #Q closed \u2716 2027-03-11 reason\n```\n- #F in code\n```\n", encoding="utf-8")
        week = jn.collect(self.vault, self.cfg, dt.date(2027, 3, 10), True)
        self.assertEqual([r["text"] for r in week], ["- [ ] #A old action", "- #D choose x"])
        everything = jn.collect(self.vault, self.cfg, dt.date(2027, 3, 10), False)
        self.assertEqual([r["letter"] for r in everything], ["A", "R", "D"])
        self.assertEqual(jn.collect(self.vault, self.cfg, dt.date(2027, 2, 1), False), [])

    def test_fact_subtypes(self):
        note = self.vault / jn.new_note(self.vault, self.cfg, dt.date(2027, 3, 1), False)["path"]
        note.write_text("- #F/way-of-working a\n- #F b\n- #F/system c \u2716 2027-03-02 gone\n", encoding="utf-8")
        rows = jn.collect(self.vault, self.cfg, dt.date(2027, 3, 1), False)
        self.assertEqual([(r["marker"], r["subtype"]) for r in rows], [("fact", "way-of-working"), ("fact", None)])

    def test_custom_markers(self):
        vault = build_vault([], {"markers": {"decision": "B", "question": "V"}})
        add_journal(vault)
        cfg = kc.load(vault)
        conv = (vault / "90_Meta" / "Journal-conventions.md").read_text(encoding="utf-8")
        self.assertIn("`#B`", conv)
        self.assertNotIn("`#D`", conv)
        note = vault / jn.new_note(vault, cfg, dt.date(2027, 3, 1), False)["path"]
        note.write_text("- #B choose\n- #V why\n- #D old letter\n- #F/system x\n", encoding="utf-8")
        rows = jn.collect(vault, cfg, dt.date(2027, 3, 1), False)
        self.assertEqual([(r["marker"], r["letter"]) for r in rows], [("decision", "B"), ("question", "V"), ("fact", "F")])

    def test_marker_rules(self):
        raw = kc.default_raw()
        del raw["markers"]
        self.assertEqual(kc.validate(raw).markers["decision"], "D")
        for bad, msg in (({"decision": "A"}, "same letters"), ({"risk": "#R"}, "letters"), ({"idea": "I"}, "unknown marker")):
            with self.subTest(bad=bad), self.assertRaisesRegex(kc.ContractError, msg):
                kc.validate({**raw, "markers": bad})

    def test_next_op(self):
        self.assertEqual(jn.next_op(self.vault, "bus"), "OP-BUS-1")
        (self.vault / "10_Projects" / "p.md").write_text("**OP-BUS-4** OP-BUSINESS-9", encoding="utf-8")
        self.assertEqual(jn.next_op(self.vault, "BUS"), "OP-BUS-5")
        with self.assertRaises(kc.ContractError):
            jn.next_op(self.vault, "a b")

    def test_custom_folder_and_values(self):
        vault = build_vault([], {"folders": {"journal": "Log"}})
        note = kc.find_config(vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        raw["values"]["type"]["daily"] = "day"
        kc.write_raw(note, raw)
        add_journal(vault)
        row = jn.new_note(vault, kc.load(vault), dt.date(2027, 3, 1), False)
        self.assertTrue(row["path"].startswith("Log/"))
        self.assertIn("type: day\n", (vault / row["path"]).read_text(encoding="utf-8"))


MEETINGS = PLUGINS / "asb-meetings"
sys.path.insert(0, str(MEETINGS / "scripts"))
import meetings as mt  # noqa: E402


def add_meetings(vault: Path) -> kc.Config:
    note = kc.find_config(vault)
    raw = kc.extract_block(note.read_text(encoding="utf-8"))
    kc.add_to_raw(raw, module="meetings")
    kc.write_raw(note, raw)
    cfg = kc.load(vault)
    sc.apply(vault, sc.collect(cfg, MEETINGS / "assets" / "vault", []))
    return cfg


class MeetingsTests(unittest.TestCase):
    DAY = dt.date(2027, 3, 15)

    def cli(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(MEETINGS / "scripts" / "meetings.py"), *map(str, args)],
                              capture_output=True, text=True)

    def test_scaffold_with_and_without_journal(self):
        for journal in (False, True):
            with self.subTest(journal=journal):
                vault = build_vault(["po"])
                if journal:
                    add_journal(vault)
                cfg = add_meetings(vault)
                text = all_text(vault)
                self.assertIsNone(LEFTOVER.search(text))
                self.assertTrue((vault / "30_Resources" / "Meetings" / "Meetings.md").is_file())
                self.assertEqual("daily note" in "".join(
                    p.read_text(encoding="utf-8") for p in (vault / "30_Resources").rglob("*.md")), False)
                self.assertEqual(kc.load(vault).value("type", "meeting"), "meeting")
                rows = sc.plan(vault, sc.collect(cfg, MEETINGS / "assets" / "vault", []))
                self.assertTrue(all(r["action"] == "keep" for r in rows), rows)

    def test_conventions_follow_the_module(self):
        on = build_vault([], {"modules": {"meetings": True}})
        off = build_vault([])
        for vault, expected in ((on, True), (off, False)):
            conv = (vault / "90_Meta" / "Conventions.md").read_text(encoding="utf-8")
            self.assertEqual("Meeting-YYYY-MM-DD" in conv, expected)
            self.assertEqual("`meeting`" in conv, expected)
            self.assertRegex(conv, r"`\n  - `")

    def test_old_config_stays_valid(self):
        raw = kc.default_raw()
        del raw["values"]["type"]["meeting"]
        kc.validate(raw)
        raw["modules"]["meetings"] = True
        with self.assertRaisesRegex(kc.ContractError, "meeting"):
            kc.validate(raw)

    def test_note(self):
        vault = build_vault([], {"fields": {"updated": "changed"}})
        cfg = add_meetings(vault)
        row = mt.new_note(vault, cfg, 'Café "sync": part 1/2', self.DAY)
        self.assertEqual(row, {"path": "30_Resources/Meetings/Meeting-2027-03-15-cafe-sync-part-1-2.md",
                               "action": "create"})
        path = vault / row["path"]
        text = path.read_text(encoding="utf-8")
        self.assertIn('title: "Café \\"sync\\": part 1/2"', text)
        self.assertIn('\n# Café "sync": part 1/2\n', text)
        self.assertIn("\ndate: 2027-03-15\n", text)
        self.assertIn(f"\nchanged: {dt.date.today().isoformat()}\n", text)
        self.assertNotIn("{{", text)
        path.write_text("mine", encoding="utf-8")
        self.assertEqual(mt.new_note(vault, cfg, 'Café "sync": part 1/2', self.DAY)["action"], "keep")
        self.assertEqual(path.read_text(encoding="utf-8"), "mine")
        with self.assertRaisesRegex(kc.ContractError, "file name"):
            mt.new_note(vault, cfg, "???", self.DAY)

    def test_day_needs_journal_and_sweep_finds_items(self):
        vault = build_vault([], {"markers": {"decision": "B"}})
        r = self.cli("files", "--vault", vault)
        self.assertEqual(r.returncode, 2)
        self.assertIn("asb-meetings:setup", r.stderr)
        add_meetings(vault)
        r = self.cli("day", "--date", self.DAY, "--vault", vault)
        self.assertEqual(r.returncode, 2)
        self.assertIn("journal", r.stderr)
        add_journal(vault)
        r = self.cli("day", "--date", self.DAY, "--vault", vault)
        self.assertEqual(r.returncode, 0, r.stderr)
        note = vault / json.loads(r.stdout)["path"]
        note.write_text(note.read_text(encoding="utf-8").replace(
            "## Reflections", "## Meetings\n\n### 10:30 Sync\n\n- summary\n- #B choose\n- #W list [owner:: Alex]\n"
            "- [ ] #A call [owner:: me] \U0001f4c5 2027-03-20\n\n## Reflections"), encoding="utf-8")
        rows = jn.collect(vault, kc.load(vault), self.DAY, False)
        self.assertEqual([r["marker"] for r in rows], ["decision", "waiting", "action"])

    def test_files_and_processed(self):
        vault = build_vault([])
        cfg = add_meetings(vault)
        capture = vault / "00_Inbox" / "capture"
        for name in ("a.vtt", "b (1).txt", "c.md", "d.PDF", "backlog.csv", ".hidden.txt"):
            (capture / name).write_text("x", encoding="utf-8")
        folder = vault / "30_Resources" / "Meetings"
        (folder / "m1.md").write_text("[[00_Inbox/capture/b (1).txt]] [[c|notes]] [[aa.vtt]]", encoding="utf-8")
        (vault / "00_Inbox" / "other.md").write_text("[[a.vtt]]", encoding="utf-8")
        rows = {Path(r["path"]).name: r["processed_in"] for r in mt.files(vault, cfg)}
        hit = ["30_Resources/Meetings/m1.md"]
        self.assertEqual(rows, {"a.vtt": [], "b (1).txt": hit, "c.md": hit, "d.PDF": []})

    def test_read(self):
        folder = Path(tempfile.mkdtemp())
        vtt = ("WEBVTT\n\nNOTE made by x\n\n1\n00:00:01.000 --> 00:00:02.000\n<v Alex Example>Hello &amp; welcome</v>\n\n"
               "2\n00:00:02.000 --> 00:00:03.000\n<v Alex Example>We choose 2027</v>\n\n"
               "00:00:03.000 --> 00:00:04.000\n<v Sam>Fine</v>\n")
        srt = "1\r\n00:00:01,000 --> 00:00:02,000\r\n<i>First</i>\r\n42\r\n\r\n2\r\n00:00:02,000 --> 00:00:03,000\r\n42\r\n"
        cases = {"a.vtt": (vtt.encode(), "Alex Example: Hello & welcome We choose 2027\nSam: Fine"),
                 "b.srt": (srt.encode("utf-8-sig"), "First\n42"),
                 "c.txt": ("caf\u00e9".encode("cp1252"), "caf\u00e9"),
                 "d.txt": ("caf\u00e9".encode("utf-16"), "caf\u00e9")}
        for name, (data, expected) in cases.items():
            (folder / name).write_bytes(data)
            with self.subTest(name=name):
                self.assertEqual(mt.read_file(folder / name), expected)
        for name, msg in (("e.pdf", "Read tool"), ("f.docx", "not supported")):
            (folder / name).write_bytes(b"x")
            with self.subTest(name=name), self.assertRaisesRegex(kc.ContractError, msg):
                mt.read_file(folder / name)


TIME = PLUGINS / "asb-time"
sys.path.insert(0, str(TIME / "scripts"))
import bookings as bk  # noqa: E402
import time_views as tv  # noqa: E402


class TimeTests(unittest.TestCase):
    MONDAY = dt.date(2027, 3, 15)

    def setUp(self):
        self.vault = build_vault(["po"])
        add_journal(self.vault)
        note = kc.find_config(self.vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        kc.add_to_raw(raw, module="time")
        kc.write_raw(note, raw)
        self.cfg = kc.load(self.vault)
        sc.apply(self.vault, sc.collect(self.cfg, TIME / "assets" / "vault", []))
        for name in ("PRJ-bus", "PRJ-bus/research"):
            path = self.vault / "10_Projects" / "PRJ-bus" / f"{name.rsplit('/', 1)[-1]}.md"
            path.parent.mkdir(exist_ok=True)
            path.write_text("x", encoding="utf-8")

    def day(self, date: dt.date, *lines: str) -> None:
        path = self.vault / jn.new_note(self.vault, self.cfg, date, False)["path"]
        path.write_text(path.read_text(encoding="utf-8") + "\n## Time\n\n" + "\n".join(lines) + "\n\n## After\n\n- 1h no\n",
                        encoding="utf-8")

    def plan(self, *rows: str) -> None:
        path = self.vault / "90_Meta" / "Time-plan.md"
        path.write_text("| Project or area | Share |\n|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")

    def test_scaffold_and_journal_needed(self):
        self.assertIsNone(LEFTOVER.search(all_text(self.vault)))
        plan, problems = bk.read_plan(self.vault, self.cfg, bk.Targets(self.vault, self.cfg))
        self.assertEqual([(r["target"], r["share"]) for r in plan], [("Leave", None)])
        self.assertEqual(problems, [])
        with self.assertRaisesRegex(kc.ContractError, "requires module 'journal'"):
            kc.add_to_raw(raw := kc.default_raw(), module="time")
            kc.validate(raw)
        conv = build_vault([], {"modules": {"journal": True, "time": True}}) / "90_Meta" / "Conventions.md"
        self.assertIn("[[Time-plan]]", conv.read_text(encoding="utf-8"))

    def test_parse(self):
        good = {"- 09:00-10:30 Talk [for:: [[A]]] [item:: 12]": (90, "A", "12", "Talk"),
                "- 9:00 \u2013 24:00 Talk [for:: [[x/A|b]]]": (900, "x/A", "", "Talk"),
                "* 45m [for:: [[A]]] Read [[B]]": (45, "A", "", "Read [[B]]"),
                "- 1h30 a [for:: [[A#h]]]": (90, "A", "", "a"), "- 1h30m a [for:: [[A]]]": (90, "A", "", "a"),
                "- 2h a [for:: [[A]]]": (120, "A", "", "a"), "- 1,5h a [for:: [[A]]]": (90, "A", "", "a")}
        for line, expected in good.items():
            with self.subTest(line=line):
                b = bk.parse_line(self.MONDAY, 1, line)
                self.assertEqual((b.minutes, b.target, b.item, b.description), expected)
        for line, reason in {"- 10:00-09:00 a [for:: [[A]]]": "not after", "- 09:75-10:00 a [for:: [[A]]]": "valid time",
                             "- 23:00-25:00 a [for:: [[A]]]": "valid time", "- 0m a [for:: [[A]]]": "zero",
                             "- 1h75 a [for:: [[A]]]": "valid duration", "- 1h a": "exactly one",
                             "- 1h a [for:: [[A]]] [for:: [[B]]]": "exactly one", "- 1h a [for:: A]": "one link",
                             "- 1h [for:: [[A]]]": "description", "- talk [for:: [[A]]]": "no time",
                             "text": "list line"}.items():
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, reason):
                bk.parse_line(self.MONDAY, 1, line)

    def test_week_against_plan(self):
        self.plan("| [[PRJ-bus]] | 60% |", "| [[Product-Owner\\|PO]] | 40 |", "| [[Leave]] | not worked |")
        self.day(self.MONDAY, "- 09:00-12:00 a [for:: [[PRJ-bus]]]", "- 1h b [for:: [[research]]]",
                 "- 13:00-15:00 c [for:: [[Team-events]]]", "- 2h d [for:: [[Overhead]]]")
        self.day(self.MONDAY + dt.timedelta(days=6), "- 8h off [for:: [[Leave]]]")
        self.day(self.MONDAY + dt.timedelta(days=7), "- 8h next week [for:: [[PRJ-bus]]]")
        first, last = self.MONDAY, self.MONDAY + dt.timedelta(days=6)
        r = bk.report(self.vault, self.cfg, first, last)
        self.assertEqual((r["minutes"], r["worked_minutes"]), (960, 480))
        self.assertEqual([(p["target"], p["planned"], p["actual"], p["difference"]) for p in r["plan"]],
                         [("PRJ-bus", 60.0, 50.0, -10.0), ("Product-Owner", 40.0, 25.0, -15.0)])
        self.assertEqual([(u["target"], u["actual"]) for u in r["unplanned"]], [("Overhead", 25.0)])
        self.assertEqual(r["not_worked"], [{"target": "Leave", "minutes": 480}])
        self.assertEqual(r["problems"]["unreadable"], [])
        self.assertEqual(r["problems"]["plan"], [])

    def test_nearest_plan_line_wins(self):
        self.plan("| [[Product-Owner]] | 50% |", "| [[Team-events]] | 50% |")
        self.day(self.MONDAY, "- 1h a [for:: [[Team-events]]]", "- 2h b [for:: [[Stakeholders]]]")
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual([p["minutes"] for p in r["plan"]], [120, 60])

    def test_problems(self):
        self.plan("| [[PRJ-bus]] | much |", "| [[Nowhere]] | 10% |", "| [[Leave]] | 50% |")
        self.day(self.MONDAY, "- 09:00-11:00 a [for:: [[PRJ-bus]]]", "- 10:00-10:30 b [for:: [[PRJ-bus]]]",
                 "- 12:00-13:00 c [for:: [[Gone]]]", "- lunch", "", "```", "- 1h in code", "```")
        p = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)["problems"]
        self.assertEqual([len(o["lines"]) for o in p["overlaps"]], [2])
        self.assertEqual([(g["from"], g["to"]) for g in p["gaps"]], [("11:00", "12:00")])
        self.assertEqual([u["target"] for u in p["unknown_targets"]], ["Gone"])
        self.assertEqual([u["text"] for u in p["unreadable"]], ["- lunch"])
        self.assertEqual(len(p["plan"]), 3)

    def test_export_check_and_cli(self):
        self.day(self.MONDAY, "- 13:00-13:20 Later; see [[x/B|the b]] [for:: [[PRJ-bus]]] [item:: 7]",
                 "- 09:00-10:00 First [for:: [[PRJ-bus]]]", "- lunch")

        def run(*args, **kw):
            return subprocess.run([sys.executable, str(TIME / "scripts" / "bookings.py"), *args, "--vault", str(self.vault)],
                                  capture_output=True, text=True, **kw)
        r = run("export", "--week", "--date", "2027-03-18")
        self.assertEqual(r.stdout.split("\n"), ["date;start;end;hours;target;item;description",
                         "2027-03-15;09:00;10:00;1.00;PRJ-bus;;First",
                         '2027-03-15;13:00;13:20;0.33;PRJ-bus;7;"Later; see the b"', ""])
        self.assertIn("1 line(s) left out", r.stderr)
        r = run("check", "--date", "2027-03-15", input="- 09:30-10:30 New [for:: [[PRJ-bus]]]\n")
        out = json.loads(r.stdout)
        self.assertEqual((out["new_minutes"], out["minutes"], len(out["problems"]["overlaps"])), (60, 140, 1))
        self.assertEqual(run("report", "--from", "2027-03-15").returncode, 2)
        targets = json.loads(run("targets").stdout)
        self.assertIn("10_Projects/PRJ-bus/PRJ-bus.md", targets)
        self.assertIn("20_Areas/Overhead/Leave.md", targets)
        self.assertNotIn("10_Projects/PRJ-bus/research.md", targets)

    MEETING_LINES = ("## Meetings", "", "### 10:30 Bus: sync [[x|y]]", "", "Attendees: A", "",
                     "### 14:00-14:45 Review", "", "### Coffee", "", "```", "### 16:00 In code", "```")

    def meeting_day(self, *bookings: str, on: bool = True) -> None:
        if on:
            self.cfg = add_meetings(self.vault)
        path = self.vault / jn.new_note(self.vault, self.cfg, self.MONDAY, False)["path"]
        path.write_text("\n".join((*self.MEETING_LINES, "", "## Time", "", *bookings)) + "\n", encoding="utf-8")

    def meetings(self) -> list[dict]:
        return bk.meetings(self.vault, self.cfg, self.MONDAY,
                           bk.load_period(self.vault, self.cfg, self.MONDAY, self.MONDAY)[0])

    def test_about_field(self):
        b = bk.parse_line(self.MONDAY, 1, "- 1h a [for:: [[A]]] [about:: [[#10 30 x|meeting]]]")
        self.assertEqual((b.about, b.description), ("#10 30 x|meeting", "a"))
        for bad in ("[about:: text]", "[about:: [[A]]] [about:: [[B]]]"):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "about"):
                bk.parse_line(self.MONDAY, 1, f"- 1h a [for:: [[A]]] {bad}")

    def test_meetings_listed_and_booked(self):
        self.meeting_day("- 13:30-14:30 Prep [for:: [[Overhead]]]")
        rows = self.meetings()
        self.assertEqual([(m["title"], m["start"], m["end"]) for m in rows],
                         [("Bus: sync [[x|y]]", "10:30", ""), ("Review", "14:00", "14:45"), ("Coffee", "", "")])
        self.assertEqual(rows[0]["link"], "[[#10 30 Bus sync x y|meeting]]")
        self.assertEqual([len(m["maybe_booked"]) for m in rows], [0, 1, 0])
        self.meeting_day(*(f"- 30m a [for:: [[Overhead]]] [about:: {m['link']}]" for m in rows[:2]),
                         "- 1h b [for:: [[Overhead]]] [about:: [[2027-03-15#coffee]]]")
        self.assertTrue(all(m["booked"] for m in self.meetings()))
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual(r["meetings_not_booked"], [])
        self.assertEqual(r["problems"]["broken_links"], [])
        text, _ = bk.export(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual(text.split("\n")[1], "2027-03-15;;;0.50;Overhead;;a")

    def test_meetings_stay_invisible(self):
        self.meeting_day(on=False)
        self.assertEqual(self.meetings(), [])
        self.assertNotIn("meetings_not_booked", bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY))
        self.cfg = add_meetings(self.vault)
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual(len(r["meetings_not_booked"]), 3)
        self.assertNotIn("meetings_not_booked", bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY + dt.timedelta(1)))

    def test_broken_links(self):
        good = ("[[research]]", "[[PRJ-bus/research|r]]", "[[#Meetings]]", "[[Home#Where things go]]", "[[#Review^x]]")
        bad = ("[[nowhere]]", "[[#11 00 Other]]", "[[Home#Nothing]]", "[[x/research]]", "[[#^code]]")
        self.meeting_day("### Review^x", *(f"- 5m a [for:: [[Overhead]]] [about:: {link}]" for link in good + bad))
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual([f"[[{b['link']}]]" for b in r["problems"]["broken_links"]], list(bad))
        self.assertEqual(r["minutes"], 50)

    def boxes(self, svg: str) -> list[dict]:
        return [e.attrib for e in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}rect")][1:]

    def draw(self, week: bool, mode: str = "write") -> tuple[dict, str]:
        row = bk.draw(self.vault, self.cfg, self.MONDAY, week, mode)
        path = self.vault / row["picture"]
        return row, path.read_text(encoding="utf-8") if path.is_file() else ""

    def test_draw_day(self):
        self.day(self.MONDAY, "- 09:00-10:30 R&D <talk> [for:: [[PRJ-bus]]]", "- 10:00-11:00 Same time [for:: [[PRJ-bus]]]",
                 "- 13:00-13:05 Call [[x|Kim]] [for:: [[Overhead]]]", "- 45m Mail [for:: [[Overhead]]]", "- broken")
        row, svg = self.draw(False, "")
        self.assertEqual((row["drawn"], row["existed"], row["shown_in_note"], svg), (False, False, False, ""))
        self.assertFalse(self.draw(False, "refresh")[0]["drawn"])
        row, svg = self.draw(False)
        self.assertEqual((row["picture"], row["embed"]),
                         ("60_Journal/Time-views/2027-03-15-time.svg", "![[2027-03-15-time.svg]]"))
        self.assertEqual((row["drawn"], row["minutes"], row["left_out"]), (True, 200, ["- broken"]))
        texts = "|".join(e.text for e in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}text"))
        for expected in ("Monday 15 March 2027", "3h20 booked", "R&D <talk>", "13:00-13:05 Call Kim",
                         "Without a time: Mail 0h45 (Overhead)"):
            self.assertIn(expected, texts)
        a, b = self.boxes(svg)[:2]  # overlapping bookings do not cover each other
        self.assertLessEqual(float(a["y"]) + float(a["height"]), float(b["y"]))
        self.assertTrue(self.draw(False, "refresh")[0]["drawn"])

    def test_draw_week(self):
        self.plan("| [[PRJ-bus]] | 100% |", "| [[Leave]] | not worked |")
        self.day(self.MONDAY, "- 20h a [for:: [[PRJ-bus]]]", "- 8h off [for:: [[Leave]]]")
        self.day(self.MONDAY + dt.timedelta(1), "- 10h b [for:: [[Overhead]]]", "- 15m c [for:: [[research]]]",
                 "- 15m d [for:: [[Product-Owner]]]")
        row, svg = self.draw(True)
        self.assertEqual((row["picture"], row["note_exists"], row["minutes"]),
                         ("60_Journal/Time-views/2027-W11-time.svg", False, 1830))
        for expected in ("Week 11, 2027", "30h30 worked", "20h00 \u00b7 65.6%", "Not worked: Leave 8h00",
                         "Other: Product-Owner 0h15 \u00b7 research 0h15",
                         "Too narrow for a number: Other 0h30 \u00b7 1.6%"):
            self.assertIn(expected, svg)
        self.assertEqual(row["not_worked_minutes"], 480)
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY + dt.timedelta(6))
        self.assertEqual({t["target"]: t["actual"] for t in r["targets"]},
                         {"PRJ-bus": 65.6, "Overhead": 32.8, "Leave": None, "research": 0.8, "Product-Owner": 0.8})
        self.assertEqual(len(self.boxes(svg)), 3)

    def test_draw_nothing(self):
        for week in (False, True):
            row, svg = self.draw(week)
            self.assertEqual((row["drawn"], row["minutes"], svg), (False, 0, ""))

    def test_picture_line_is_no_booking(self):
        self.day(self.MONDAY, "- 1h a [for:: [[Overhead]]]", "", "![[2027-03-15-time.svg]]", "- ![[x.png|300]]", "![y](z.png)",
                 "![[2027-03-15-time.svg]] 1h")
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual([u["text"] for u in r["problems"]["unreadable"]], ["![[2027-03-15-time.svg]] 1h"])
        self.assertTrue(self.draw(False)[0]["shown_in_note"])

    def test_picture_geometry(self):
        for sizes in ([1], [5, 3, 1], [100, 1, 1, 1], list(range(30, 0, -1))):
            with self.subTest(sizes=sizes):
                places = tv.squarify(sizes, 10, 20, 600, 300)
                for size, (x, y, w, h) in zip(sizes, places):
                    self.assertAlmostEqual(w * h, 180000 * size / sum(sizes), places=3)
                    self.assertTrue(x >= 9.99 and y >= 19.99 and x + w <= 610.01 and y + h <= 320.01)
        self.assertLess(tv.text_width("Release check", 13), 95)  # fits in the bar of one hour
        self.assertGreater(tv.text_width("Release check", 13), 88)
        order = [f"p{i}" for i in range(20)]
        self.assertEqual(tv.pick_colours(["p3"], order)["p3"], tv.pick_colours(["p1", "p3", "new"], order)["p3"])
        self.assertEqual(len(set(tv.pick_colours(["p0", "p8", "p16", "a", "b"], order).values())), 5)


PI = PLUGINS / "asb-pi-cadence"
import pi_calendar as pc  # noqa: E402


class PiCadenceTests(unittest.TestCase):
    MONDAY = dt.date(2027, 1, 11)

    def setUp(self):
        self.vault = build_vault(["po"])
        note = kc.find_config(self.vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        kc.add_to_raw(raw, module="pi-cadence")
        kc.write_raw(note, raw)
        self.cfg = kc.load(self.vault)
        sc.apply(self.vault, sc.collect(self.cfg, PI / "assets" / "vault", []))

    def add(self, name="PI-1", start=None, write=True, count=5, weeks=2, ip=True):
        return pc.add(self.vault, self.cfg, name, start or self.MONDAY, count, weeks, ip, write)

    def test_scaffold(self):
        self.assertIsNone(LEFTOVER.search(all_text(self.vault)))
        self.assertEqual(pc.load(self.vault, self.cfg), ([], []), "the PI area hub is not a PI")
        conv = build_vault([], {"modules": {"pi-cadence": True}}) / "90_Meta" / "Conventions.md"
        self.assertIn("| PI note |", conv.read_text(encoding="utf-8"))

    def test_preview_then_write(self):
        out = self.add(write=False)
        self.assertEqual((out["note"], out["written"], out["start_day"], out["end"]),
                         ("create", False, "Monday", "2027-03-21"))
        self.assertEqual([r["label"] for r in out["iterations"]], ["1", "2", "3", "4", "IP"])
        self.assertFalse((self.vault / out["path"]).exists())
        self.add()
        text = (self.vault / "20_Areas" / "PI" / "PI-1" / "PI-1.md").read_text(encoding="utf-8")
        self.assertIn("| IP | 2027-03-08 | 2027-03-21 |", text)
        self.assertNotIn("{{", text)
        again = self.add(start=dt.date(2028, 1, 3))
        self.assertEqual((again["note"], again["written"], again["iterations"][0]["start"]),
                         ("exists", False, "2027-01-11"))

    def test_other_lengths_and_overlap(self):
        self.add()
        out = self.add("PI-2", dt.date(2027, 3, 15), write=False, count=4, weeks=3, ip=False)
        self.assertEqual([r["label"] for r in out["iterations"]], ["1", "2", "3", "4"])
        self.assertEqual((out["end"], out["overlaps"]), ("2027-06-06", ["PI-1"]))
        with self.assertRaisesRegex(kc.ContractError, "1 to 12"):
            self.add("PI-3", count=0)
        for name in ("", "PI", "a/b", "a|b", ".hidden", " PI-4"):
            with self.subTest(name=name), self.assertRaisesRegex(kc.ContractError, "cannot be the name"):
                self.add(name)

    def test_extends_the_note_of_an_earlier_close(self):
        folder = self.vault / "20_Areas" / "Product-Owner" / "ART-coordination" / "PI-9"
        folder.mkdir(parents=True)
        note = folder / "PI-9.md"
        body = "---\ntype: moc\nupdated: 2026-01-01\n---\n\n# PI-9\n\n## Predictability\n\n80%\n"
        note.write_text(body, encoding="utf-8")
        self.assertEqual(pc.pi_folder(self.vault, self.cfg, "PI-9").as_posix(),
                         "20_Areas/Product-Owner/ART-coordination/PI-9")
        out = self.add("PI-9")
        self.assertEqual(out["note"], "extend")
        text = note.read_text(encoding="utf-8")
        self.assertIn("## Predictability\n\n80%\n\n## Iterations\n\n| Iteration |", text)
        self.assertIn(f"updated: {dt.date.today().isoformat()}", text)
        self.assertEqual([p["name"] for p in pc.load(self.vault, self.cfg)[0]], ["PI-9"])

    def test_area_note_links_every_pi(self):
        hub = self.vault / "20_Areas" / "PI" / "PI.md"
        self.add()
        text = hub.read_text(encoding="utf-8")
        self.assertIn("## Program Increments\n\n- [[PI-1]]\n", text)
        hub.write_text(text.replace("- [[PI-1]]\n", ""), encoding="utf-8")
        self.assertEqual(self.add("PI-2", dt.date(2027, 4, 5), write=False)["hub_links"], ["PI-1", "PI-2"])
        self.add("PI-2", dt.date(2027, 4, 5))
        self.add("PI-3", dt.date(2027, 7, 5))
        self.assertIn("- [[PI-1]]\n- [[PI-2]]\n- [[PI-3]]\n", hub.read_text(encoding="utf-8"))

    def test_names_pis_without_a_calendar(self):
        folder = self.vault / "20_Areas" / "Product-Owner" / "ART-coordination" / "PI-9"
        folder.mkdir(parents=True)
        (folder / "PIO-PI-9-1-x.md").write_text("x", encoding="utf-8")
        self.assertEqual(self.add(write=False)["without_calendar"], ["PI-9"])
        self.add()
        self.assertEqual(pc.status(self.vault, self.cfg, self.MONDAY)["without_calendar"], ["PI-9"])

    def test_one_note_per_name(self):
        (self.vault / "10_Projects" / "PI-1.md").write_text("x", encoding="utf-8")
        with self.assertRaisesRegex(kc.ContractError, "already exists"):
            self.add()

    def test_status(self):
        self.add()
        self.add("PI-2", dt.date(2027, 4, 5))
        s = pc.status(self.vault, self.cfg, dt.date(2027, 1, 27))
        self.assertEqual((s["pi"]["name"], s["pi"]["day"], s["pi"]["days"]), ("PI-1", 17, 70))
        self.assertEqual(s["iteration"], {"label": "2", "start": "2027-01-25", "end": "2027-02-07", "day": 3,
                                          "days": 14, "days_left": 11, "weekdays_left": 7})
        self.assertEqual(s["next_iteration"]["label"], "3")
        last = pc.status(self.vault, self.cfg, dt.date(2027, 3, 21))
        self.assertEqual((last["iteration"]["label"], last["iteration"]["days_left"], last["next_iteration"],
                          last["next_pi"]["name"]), ("IP", 0, None, "PI-2"))
        between = pc.status(self.vault, self.cfg, dt.date(2027, 3, 25))
        self.assertEqual((between["pi"], between["previous_pi"]["name"], between["next_pi"]["name"]),
                         (None, "PI-1", "PI-2"))

    def test_edited_table(self):
        self.add()
        note = self.vault / "20_Areas" / "PI" / "PI-1" / "PI-1.md"
        text = note.read_text(encoding="utf-8")
        note.write_text(text.replace("| 2 | 2027-01-25 |", "| 2 | 2027-02-01 |"), encoding="utf-8")
        s = pc.status(self.vault, self.cfg, dt.date(2027, 1, 27))
        self.assertEqual((s["iteration"], s["previous_iteration"]["label"], s["next_iteration"]["label"]),
                         (None, "1", "2"))
        for old, new, reason in (("2027-01-25", "25/01", "must be dates"), ("2027-01-25", "2027-01-20", "starts before"),
                                 ("| 2 |", "| 1 |", "twice"), ("2027-02-07", "2027-01-01", "before the start")):
            with self.subTest(reason=reason):
                note.write_text(text.replace(old, new), encoding="utf-8")
                pis, problems = pc.load(self.vault, self.cfg)
                self.assertEqual(pis, [])
                self.assertRegex(problems[0], rf"PI-1\.md, line \d+: .*{reason}")

    def test_period_and_module_off(self):
        self.add()
        day = dt.date(2027, 2, 9)
        self.assertEqual(pc.period(self.vault, self.cfg, "current", None, day),
                         (self.MONDAY, dt.date(2027, 3, 21), {"pi": "PI-1"}))
        self.assertEqual(pc.period(self.vault, self.cfg, "current", "current", day)[2], {"pi": "PI-1", "iteration": "3"})
        self.assertEqual(pc.period(self.vault, self.cfg, "pi-1", "ip", day)[:2], (dt.date(2027, 3, 8), dt.date(2027, 3, 21)))
        for args, reason in ((("current", None, dt.date(2028, 1, 1)), "Known: PI-1"),
                             (("PI-7", None, day), "no calendar"), (("PI-1", "9", day), "Iterations: 1, 2, 3, 4, IP")):
            with self.subTest(reason=reason), self.assertRaisesRegex(kc.ContractError, reason):
                pc.period(self.vault, self.cfg, *args)
        with self.assertRaisesRegex(kc.ContractError, "asb-pi-cadence:setup"):
            pc.period(self.vault, kc.load(build_vault([])), "current", None, day)

    def test_time_report_of_an_iteration(self):
        add_journal(self.vault)
        note = kc.find_config(self.vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        kc.add_to_raw(raw, module="time")
        kc.write_raw(note, raw)
        sc.apply(self.vault, sc.collect(kc.load(self.vault), TIME / "assets" / "vault", []))
        self.add()
        cfg = kc.load(self.vault)
        for date, line in ((self.MONDAY, "- 1h in [for:: [[Overhead]]]"),
                           (dt.date(2027, 1, 25), "- 2h out [for:: [[Overhead]]]")):
            path = self.vault / jn.new_note(self.vault, cfg, date, False)["path"]
            path.write_text(path.read_text(encoding="utf-8") + f"\n## Time\n\n{line}\n", encoding="utf-8")

        def run(*args):
            return subprocess.run([sys.executable, str(TIME / "scripts" / "bookings.py"), *args,
                                   "--vault", str(self.vault)], capture_output=True, text=True)

        r = run("report", "--iteration", "1", "--date", "2027-01-27")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual((out["pi"], out["iteration"], out["from"], out["to"], out["minutes"]),
                         ("PI-1", "1", "2027-01-11", "2027-01-24", 60))
        self.assertEqual(len(run("export", "--pi", "PI-1").stdout.splitlines()), 3)
        self.assertIn("without --week", run("report", "--pi", "--week").stderr)


class IterationCheckTests(unittest.TestCase):
    SCRIPT = PLUGINS / "asb-role-po" / "scripts" / "iteration_check.py"
    CSV = ("ID,Work Item Type,Title,State,Story Points,Acceptance Criteria,Tags,Iteration Path\n"
           "1,User Story,Book,Active,5,done when booked,,P\\Sprint 1\n"
           "2,User Story,Cancel,New,,,team; Blocked,P\\Sprint 1\n"
           "3,Task,Write it,New,,,,P\\Sprint 1\n"
           "4,Bug,Later,New,M,,,P\\Sprint 2\n")

    def setUp(self):
        self.vault = build_vault(["po"])
        (self.vault / "00_Inbox" / "capture").mkdir(parents=True, exist_ok=True)
        (self.vault / "00_Inbox" / "capture" / "s.csv").write_text(self.CSV, encoding="utf-8")

    def run_check(self, *args, items=None):
        source = ["--items", "-"] if items is not None else ["--file", "00_Inbox/capture/s.csv"]
        r = subprocess.run([sys.executable, str(self.SCRIPT), *source, "--date", "2027-01-06", *args,
                            "--vault", str(self.vault)], capture_output=True, text=True, input=items)
        return r, (json.loads(r.stdout) if r.returncode == 0 else None)

    def snapshot(self, name, date, scope):
        folder = self.vault / "20_Areas" / "Product-Owner" / "Backlog-management"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.md").write_text(
            f"---\nsnapshot: {date}\nscope: {scope}\n---\n\n## Items\n\n"
            "| # | Item | Type | Status | Ready? | Note |\n|---|---|---|---|---|---|\n"
            "| 1 | Book | story | New | yes | |\n| 9 | Gone [[A\\|b]] | story | New | no | |\n", encoding="utf-8")

    def test_asks_which_iteration(self):
        self.assertEqual(self.run_check()[1], {"date": "2027-01-06", "choose": ["Sprint 1", "Sprint 2"]})
        self.assertIn("Sprint 1, Sprint 2", self.run_check("--iteration", "Sprint 9")[0].stderr)

    def test_counts(self):
        out = self.run_check("--iteration", "sprint 1", "--start", "2027-01-04", "--end", "2027-01-15")[1]
        self.assertEqual((out["iteration"], out["items"], out["tasks"], out["size"]), ("Sprint 1", 2, 1, 5))
        self.assertEqual(out["states"], {"Active": {"items": 1, "size": 5}, "New": {"items": 1, "size": 0}})
        for key in ("without_size", "without_criteria", "blocked"):
            self.assertEqual([i["id"] for i in out[key]], ["2"], key)
        self.assertEqual((out["dates"]["day"], out["dates"]["days_left"], out["dates"]["weekdays_left"]), (3, 9, 7))
        self.assertEqual((out["unknown"], out["snapshot"]), ([], None))
        self.assertEqual(self.run_check("--iteration", "Sprint 2")[1]["size_not_a_number"][0]["id"], "4")

    def test_unknown_is_not_empty(self):
        out = self.run_check(items='[{"id": 7, "type": "story", "title": "x", "state": "New"}]')[1]
        self.assertEqual(out["unknown"], ["size", "acceptance criteria", "blocked"])
        self.assertEqual((out["without_size"], out["without_criteria"], out["dates"]), ([], [], {"source": None}))
        self.assertTrue(out["all_items_counted"])
        self.assertEqual(self.run_check(items="{}")[0].returncode, 2)

    def test_snapshot_of_this_iteration(self):
        self.snapshot("old", "2026-12-01", "Sprint 1")
        self.snapshot("other", "2027-01-05", "Sprint 10")
        self.snapshot("later", "2027-01-07", "Sprint 1")
        dates = ("--iteration", "Sprint 1", "--start", "2027-01-04", "--end", "2027-01-15")
        self.assertIsNone(self.run_check(*dates)[1]["snapshot"])
        self.snapshot("now", "2027-01-04", "Team Sprint 1")
        found = self.run_check(*dates)[1]["snapshot"]
        self.assertEqual((found["date"], [i["id"] for i in found["added"]], [i["id"] for i in found["removed"]]),
                         ("2027-01-04", ["2"], ["9"]))

    def test_dates_come_from_the_pi_calendar(self):
        self.vault = build_vault(["po"])
        note = kc.find_config(self.vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        kc.add_to_raw(raw, module="pi-cadence")
        kc.write_raw(note, raw)
        sc.apply(self.vault, sc.collect(kc.load(self.vault), PLUGINS / "asb-pi-cadence" / "assets" / "vault", []))
        pc.add(self.vault, kc.load(self.vault), "PI-1", dt.date(2027, 1, 4), 5, 2, True, True)
        item = '[{"id": 1, "type": "story", "title": "x", "state": "New"}]'
        out = self.run_check("--start", "2027-01-05", "--end", "2027-01-18", items=item)[1]["dates"]
        self.assertEqual((out["source"], out["pi"], out["label"], out["end"]), ("PI calendar", "PI-1", "1", "2027-01-17"))
        self.assertEqual(out["backlog_tool_dates"], {"start": "2027-01-05", "end": "2027-01-18"})


LEDGER = PLUGINS / "asb-ledger"
import ledger as lg  # noqa: E402


class LedgerTests(unittest.TestCase):
    MONDAY = dt.date(2027, 3, 15)
    TREE = "| 100 | Run |  |  | 50% |\n| 110 | Support | 100 |  |  |\n| 200 | Change |  | 60 |  |\n"

    def setUp(self):
        self.vault = build_vault([])
        add_journal(self.vault)
        note = kc.find_config(self.vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        for module in ("time", "ledger"):
            kc.add_to_raw(raw, module=module)
        kc.write_raw(note, raw)
        self.cfg = kc.load(self.vault)
        for assets in (TIME / "assets" / "vault", LEDGER / "assets" / "vault"):
            sc.apply(self.vault, sc.collect(self.cfg, assets, []))
        self.tree(self.TREE)
        for name in ("PRJ-bus/PRJ-bus", "PRJ-bus/research/research", "PRJ-new/PRJ-new"):
            path = self.vault / "10_Projects" / f"{name}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("---\ntype: project\nupdated: 2026-01-01\n---\n\n# x\n\nledger: 999\n", encoding="utf-8")

    def tree(self, rows: str) -> None:
        note = self.vault / "90_Meta" / "Ledger.md"
        head = "|---|---|---|---|---|\n"
        text = note.read_text(encoding="utf-8")
        before, _, after = text.partition(head)
        note.write_text(before + head + rows + "\n- **Parent**" + after.partition("- **Parent**")[2], encoding="utf-8")

    def day(self, *lines: str) -> None:
        path = self.vault / jn.new_note(self.vault, self.cfg, self.MONDAY, False)["path"]
        path.write_text(path.read_text(encoding="utf-8") + "\n## Time\n\n" + "\n".join(lines) + "\n", encoding="utf-8")

    def test_scaffold(self):
        self.assertIsNone(LEFTOVER.search(all_text(self.vault)))
        conv = build_vault([], {"modules": {"ledger": True}}) / "90_Meta" / "Conventions.md"
        self.assertIn("[[Ledger]]", conv.read_text(encoding="utf-8"))
        fresh = build_vault([], {"modules": {"ledger": True}})
        cfg = kc.load(fresh)
        sc.apply(fresh, sc.collect(cfg, LEDGER / "assets" / "vault", []))
        self.assertEqual(lg.read_tree(fresh, cfg), ({}, []))

    def test_tree_errors(self):
        for rows, reason in (("| 1 | a |  |  |  |\n| 1 | b |  |  |  |\n", "listed twice"),
                             ("| 1 | a | 9 |  |  |\n", "does not exist"),
                             ("| 1 | a | 2 |  |  |\n| 2 | b | 1 |  |  |\n", "circle"),
                             ("| 1 | a |  | half |  |\n", "not a percentage"),
                             ("| 1 | a |  | 60 | 40 |\n", "above the largest"),
                             ("| 1 2 | a |  |  |  |\n", "not an account number")):
            with self.subTest(reason=reason):
                self.tree(rows)
                self.assertIn(reason, " ".join(lg.read_tree(self.vault, self.cfg)[1]))

    def test_assign_and_inherit(self):
        bus = Path("10_Projects/PRJ-bus/PRJ-bus.md")
        out = lg.assign(self.vault, self.cfg, "PRJ-bus", "110", False)
        self.assertEqual((out["before"], out["written"]), ("", False))
        self.assertEqual(lg.own_account(self.vault, self.cfg, bus), "")
        lg.assign(self.vault, self.cfg, "PRJ-bus", "110", True)
        text = (self.vault / bus).read_text(encoding="utf-8")
        self.assertIn(f"updated: {dt.date.today().isoformat()}\nledger: \"110\"\n---\n\n# x\n\nledger: 999\n", text)
        self.assertEqual(lg.account_of(self.vault, self.cfg, Path("10_Projects/PRJ-bus/research/research.md")), "110")
        lg.assign(self.vault, self.cfg, "PRJ-bus", "200", True)
        self.assertEqual((self.vault / bus).read_text(encoding="utf-8").count("\nledger: \""), 1)
        with self.assertRaisesRegex(kc.ContractError, "not in the tree"):
            lg.assign(self.vault, self.cfg, "PRJ-new", "999", True)
        view = lg.overview(self.vault, self.cfg)
        self.assertIn("10_Projects/PRJ-new/PRJ-new.md", view["unlinked"])
        self.assertEqual(len(view["accounts"][2]["notes"]), 2)

    def test_report_and_export(self):
        lg.assign(self.vault, self.cfg, "PRJ-bus", "110", True)
        self.day("- 3h a [for:: [[PRJ-bus]]]", "- 1h b [for:: [[PRJ-bus]]] [ledger:: 200]",
                 "- 1h c [for:: [[PRJ-new]]]", "- 1h d [for:: [[PRJ-new]]] [ledger:: 777]",
                 "- 2h off [for:: [[Leave]]]")
        r = bk.report(self.vault, self.cfg, self.MONDAY, self.MONDAY)
        self.assertEqual([(a["account"], a["minutes"], a["actual"], a["guardrail"]) for a in r["accounts"]],
                         [("100", 180, 50.0, "within"), ("110", 180, 50.0, None), ("200", 60, 16.7, "below")])
        self.assertEqual(r["no_account"], [{"target": "PRJ-new", "minutes": 60}])
        self.assertEqual([u["account"] for u in r["problems"]["unknown_accounts"]], ["777"])
        lines = bk.export(self.vault, self.cfg, self.MONDAY, self.MONDAY)[0].splitlines()
        self.assertTrue(lines[0].endswith(";description;account"))
        self.assertEqual([ln.rsplit(";", 1)[1] for ln in lines[1:]], ["110", "200", "", "777", ""])

    def test_module_off(self):
        self.day("- 1h a [for:: [[PRJ-bus]]]")
        note = kc.find_config(self.vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        raw["modules"]["ledger"] = False
        kc.write_raw(note, raw)
        cfg = kc.load(self.vault)
        self.assertNotIn("accounts", bk.report(self.vault, cfg, self.MONDAY, self.MONDAY))
        self.assertTrue(bk.export(self.vault, cfg, self.MONDAY, self.MONDAY)[0].startswith(
            "date;start;end;hours;target;item;description\n"))


class GuardTests(unittest.TestCase):
    HOOK = PLUGINS / "asb-core" / "hooks" / "guard_obsidian_cli.py"

    def run_hook(self, cmd: str) -> str:
        """'deny' or 'allow'. A refusal is JSON on stdout, the form Claude Code and Copilot both read."""
        payload = json.dumps({"tool_input": {"command": cmd}})
        r = subprocess.run([sys.executable, str(self.HOOK)], input=payload, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        if not r.stdout.strip():
            return "allow"
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertTrue(out["permissionDecisionReason"])
        return out["permissionDecision"]

    def test_blocks(self):
        for cmd in ("obsidian delete --help", "obsidian move to=Archive", "obsidian delete file=x permanent",
                    "cd v && /usr/local/bin/obsidian create -n x"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.run_hook(cmd), "deny")

    def test_allows(self):
        for cmd in ("obsidian help delete", "obsidian move file=x to=Archive ; ls -la",
                    "obsidian search query=adr", "grep -r obsidian --include=*.md ."):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.run_hook(cmd), "allow")


class RepoTests(unittest.TestCase):
    def test_twins_in_sync(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_no_leaks(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "lint-leaks.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def lint(self, text: str, patterns: str | None):
        folder = Path(tempfile.mkdtemp())
        (folder / "note.md").write_text(text, encoding="utf-8")
        named = folder / "patterns.txt"
        if patterns is not None:
            named.write_text(patterns, encoding="utf-8")
        env = {**os.environ, "LEAK_PATTERNS": str(named)}
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "lint-leaks.py"), str(folder / "note.md")],
                              env=env, capture_output=True, text=True)

    def test_leak_patterns_come_from_a_private_file(self):
        r = self.lint("Ask ExampleCorp\n", "# comment\n\n\\bexamplecorp\\b\n")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("ExampleCorp", r.stdout)

    def test_leak_lint_blocks_home_folders(self):
        r = self.lint("see /Us" + "ers/someone/vault\n", "")
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_leak_lint_stops_on_an_unusable_pattern_file(self):
        self.assertEqual(self.lint("fine\n", None).returncode, 2)
        self.assertEqual(self.lint("fine\n", "(\n").returncode, 2)

    def test_skills_have_stage_zero(self):
        skills = sorted(PLUGINS.glob("*/skills/*/SKILL.md"))
        self.assertGreater(len(skills), 0)
        for s in skills:
            text = s.read_text(encoding="utf-8")
            with self.subTest(skill=str(s.relative_to(ROOT))):
                self.assertRegex(text, r'^---\nname: [a-z-]+\ndescription: "', "frontmatter")
                self.assertIn("${CLAUDE_PLUGIN_ROOT}/references/workflow.md", text)
                self.assertIn("${CLAUDE_PLUGIN_ROOT}/scripts/", text)

    def test_marketplace_matches_manifests(self):
        mp = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        for entry in mp["plugins"]:
            manifest = json.loads((ROOT / entry["source"] / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
            with self.subTest(plugin=entry["name"]):
                self.assertEqual(manifest["name"], entry["name"])
                self.assertEqual(manifest["version"], entry["version"])

class SkillPathTests(unittest.TestCase):
    """A tool that does not fill in the plugin variables must still find the scripts."""

    def test_every_skill_says_how_to_resolve_the_variables(self):
        lines = {}
        for skill in sorted(PLUGINS.glob("*/skills/*/SKILL.md")):
            text = skill.read_text(encoding="utf-8")
            found = [line for line in text.splitlines() if line.startswith("Paths: ")]
            self.assertEqual(len(found), 1, skill)
            lines[found[0]] = skill
            # in braces after a dollar sign, Claude Code would replace the names in the sentence itself
            self.assertNotIn("${", found[0])
        self.assertEqual(len(lines), 1, list(lines.values()))


if __name__ == "__main__":
    unittest.main()
