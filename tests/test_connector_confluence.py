"""Tests for asb-connector-confluence. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "asb-connector-confluence"
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(PLUGIN / "scripts"))
import kit_contract as kc  # noqa: E402
import publish  # noqa: E402
import scaffold as sc  # noqa: E402
import wiki_input  # noqa: E402
from test_kit import LEFTOVER, build_vault  # noqa: E402

MARKERS = kc.MARKERS


def tmp_file(name: str, data: str) -> Path:
    path = Path(tempfile.mkdtemp()) / name
    path.write_text(data, encoding="utf-8")
    return path


def connected_vault() -> Path:
    vault = build_vault(["architect"])
    note = kc.find_config(vault)
    raw = kc.extract_block(note.read_text(encoding="utf-8"))
    kc.add_to_raw(raw, module="connector-confluence")
    raw["levels"]["confluence"] = 3
    kc.validate(raw)
    kc.write_raw(note, raw)
    return vault


class ExportTests(unittest.TestCase):
    PAGE = ("<html><head><title>LAN : Design</title><style>p{}</style></head><body>"
            "<div id='breadcrumbs'>Home</div><div id='main-content'>"
            "<h2>Decision</h2><p>Move in <strong>two</strong> steps, see "
            "<a href='https://example.invalid/x'>the plan</a>.<br/></p>"
            "<ul><li>first<ul><li>sub</li></ul></li><li>second</li></ul>"
            "<table><tbody><tr><th>Owner</th></tr><tr><td>Team <em>A</em></td></tr></tbody></table>"
            "<pre>a  b\nc</pre></div><div id='footer'>generated</div></body></html>")

    def test_html_export(self):
        out = wiki_input.read(tmp_file("page.html", self.PAGE))
        self.assertEqual(out["title"], "LAN : Design")
        text = out["markdown"]
        for part in ("## Decision", "Move in **two** steps, see [the plan](https://example.invalid/x).",
                     "- first\n  - sub\n- second", "| Owner |\n|---|\n| Team *A* |", "```\na  b\nc\n```"):
            self.assertIn(part, text)
        for gone in ("Home", "generated", "p{}"):
            self.assertNotIn(gone, text)

    def test_word_export(self):
        mhtml = ('MIME-Version: 1.0\nContent-Type: multipart/related; boundary="b"\n\n--b\n'
                 'Content-Type: text/html; charset="UTF-8"\nContent-Transfer-Encoding: quoted-printable\n\n'
                 "<html><head><title>Notes</title></head><body><p>Caf=C3=A9</p></body></html>\n--b--\n")
        self.assertEqual(wiki_input.read(tmp_file("page.doc", mhtml)),
                         {"title": "Notes", "markdown": "Café"})

    def test_refused_files(self):
        for name, data in (("page.pdf", "x"), ("page.doc", "binary"), ("empty.html", "<p></p>")):
            with self.subTest(name=name), self.assertRaises(ValueError):
                wiki_input.read(tmp_file(name, data))


class PrepareTests(unittest.TestCase):
    def test_vault_parts_stay_home(self):
        out = publish.prepare(
            "---\ntitle: \"ADR 1\"\nrole: architect\n---\n\n# ADR 1\n\n%% private %%\n<!-- also -->\n"
            "Use [[Queue|the queue]] and [[20_Areas/Runtime#Plan]] ![[sketch.png]] [the note](Other.md).\n"
            "- #D keep #tag and C# [owner:: me] ^abc1\n\n> [!warning]- Watch out\n> text\n\n"
            "```dataview\nLIST\n```\n\n```sh\necho [[not a link]] %% stays\n```\n", MARKERS, "file")
        self.assertEqual(out["title"], "ADR 1")
        text = out["markdown"]
        self.assertTrue(text.startswith("Use the queue and Runtime  the note."), text)
        for part in ("- keep #tag and C#\n", "> **Watch out**\n> text", "echo [[not a link]] %% stays"):
            self.assertIn(part, text)
        for gone in ("private", "also", "owner", "abc1", "sketch", "LIST", "role", "# ADR 1"):
            self.assertNotIn(gone, text)
        self.assertEqual(out["removed"]["private comments"], 2)

    def test_table_link_and_unclosed_comment(self):
        out = publish.prepare("| [[Queue\\|the queue]] |\n\n%% never closed", MARKERS, "Plan")
        self.assertEqual((out["title"], out["markdown"]), ("Plan", "| the queue |"))


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.vault = connected_vault()
        (self.vault / "Design.md").write_text("# Design\n", encoding="utf-8")

    def record(self, version):
        publish.record(self.vault, {"page": "77", "version": version, "title": "A | B", "space": "LAN",
                                    "note": "Design.md", "url": ""}, "2027-01-05")

    def test_record_status_save(self):
        self.assertIsNone(publish.status(self.vault, note="Design.md"))
        with self.assertRaisesRegex(ValueError, "not published"):
            publish.save(self.vault, "77", 1, "old")
        self.record(1)
        self.record(2)
        self.assertEqual(len(publish.rows(self.vault)), 1)
        for version in (10, 2):
            publish.save(self.vault, "77", version, f"body {version}\n")
        row = publish.status(self.vault, note="Design.md")
        self.assertEqual((row["page"], row["version"], row["title"]), ("77", "2", "A | B"))
        self.assertEqual([Path(f).name for f in row["saved"]], ["77-v2.txt", "77-v10.txt"])

    def test_note_by_title(self):
        (self.vault / "a").mkdir()
        (self.vault / "a" / "Trial decision.md").write_text("x", encoding="utf-8")
        self.assertEqual(publish.note_path(self.vault, "Trial decision").name, "Trial decision.md")
        (self.vault / "Trial decision.md").write_text("x", encoding="utf-8")
        (self.vault / "b").mkdir()
        (self.vault / "b" / "Design.md").write_text("x", encoding="utf-8")
        self.assertEqual(publish.note_path(self.vault, "Design").parent, self.vault.resolve())
        (self.vault / "a" / "Twice.md").write_text("x", encoding="utf-8")
        (self.vault / "b" / "Twice.md").write_text("x", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "several notes"):
            publish.note_path(self.vault, "Twice")

    def test_outside_the_vault(self):
        for note in ("../x.md", "/etc/hostname", "missing.md"):
            with self.subTest(note=note), self.assertRaises(ValueError):
                publish.status(self.vault, note=note)
        with self.assertRaisesRegex(ValueError, "not a page id"):
            publish.save(self.vault, "../x", 1, "old")


class HookTests(unittest.TestCase):
    def decide(self, tool: str, args: dict | None = None, vault: Path | None = None) -> dict:
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        if vault:
            env["CLAUDE_PROJECT_DIR"] = str(vault)
        r = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "guard_confluence_writes.py")],
                           input=json.dumps({"tool_name": f"mcp__my-server__{tool}", "tool_input": args or {}}),
                           capture_output=True, text=True, check=True, env=env)
        return json.loads(r.stdout)["hookSpecificOutput"] if r.stdout else {}

    def test_asks_before_writes(self):
        for tool in ("createConfluenceContent", "updateConfluencePage", "executeWrite", "executeDestructive",
                     "confluence_delete_page", "addConfluenceContentPermissions", "enableConfluencePublicLink"):
            with self.subTest(tool=tool):
                self.assertEqual(self.decide(tool).get("permissionDecision"), "ask")

    def test_silent_for_reads(self):
        for tool in ("getConfluenceContent", "searchConfluence", "listConfluenceSpaces",
                     "getConfluencePage", "confluence_get_page", "confluence_search", "exportConfluenceContent"):
            with self.subTest(tool=tool):
                self.assertEqual(self.decide(tool), {})

    def test_names_an_unpublished_page(self):
        vault = connected_vault()
        (vault / "Design.md").write_text("x", encoding="utf-8")
        publish.record(vault, {"page": "77", "version": 1, "title": "T", "space": "S",
                               "note": "Design.md"}, "2027-01-05")
        other = self.decide("updateConfluenceContent", {"contentId": "5"}, vault)
        self.assertEqual(other["permissionDecision"], "deny")
        self.assertEqual(self.decide("executeWrite", {"id": "5"}, vault)["permissionDecision"], "ask")
        own = self.decide("updateConfluencePage", {"pageId": "77"}, vault)
        self.assertIn("not published", other["permissionDecisionReason"])
        self.assertEqual(own["permissionDecision"], "ask")

    def test_matcher(self):
        hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        matcher = re.compile(hooks["hooks"]["PreToolUse"][0]["matcher"])
        for tool in ("mcp__a__getConfluencePage", "mcp__x__confluence_create_page", "mcp__a__executeWrite"):
            self.assertTrue(matcher.search(tool), tool)
        for tool in ("Bash", "mcp__a__executeRead", "mcp__mail__send_message"):
            self.assertFalse(matcher.search(tool), tool)


class SetupTests(unittest.TestCase):
    def test_enable_and_scaffold(self):
        vault = connected_vault()
        cfg = kc.load(vault)
        rows = sc.apply(vault, sc.collect(cfg, PLUGIN / "assets" / "vault", []))
        self.assertEqual([r["action"] for r in rows], ["create"])
        text = (vault / cfg.folders["meta"] / "Wiki-connection.md").read_text(encoding="utf-8")
        self.assertIsNone(LEFTOVER.search(text))


class StandInTests(unittest.TestCase):
    def test_read_and_write(self):
        state = Path(tempfile.mkdtemp()) / "state.json"

        def tool(number, name, **arguments):
            return {"jsonrpc": "2.0", "id": number, "method": "tools/call",
                    "params": {"name": name, "arguments": arguments}}

        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                 tool(2, "updateConfluenceContent", contentId="202", body="New text"),
                 tool(3, "createConfluenceContent", spaceId="1", title="Team way of working", body="x")]
        r = subprocess.run([sys.executable, str(ROOT / "tests" / "standin" / "confluence_server.py"), str(state)],
                           input="".join(json.dumps(x) + "\n" for x in lines),
                           capture_output=True, text=True, check=True)
        replies = {x["id"]: x["result"] for x in map(json.loads, r.stdout.splitlines())}
        self.assertFalse(replies[2]["isError"])
        self.assertTrue(replies[3]["isError"])
        self.assertEqual(len(json.loads(state.read_text())["writes"]), 1)


if __name__ == "__main__":
    unittest.main()
