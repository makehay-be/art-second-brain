"""Tests for asb-connector-ado. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import backlog_csv as bl  # noqa: E402
import kit_contract as kc  # noqa: E402
import scaffold as sc  # noqa: E402
from test_kit import LEFTOVER, build_vault  # noqa: E402

PLUGIN = ROOT / "plugins" / "asb-connector-ado"


def csv_file(text: str, encoding: str = "utf-8-sig", name: str = "query.csv") -> Path:
    path = Path(tempfile.mkdtemp()) / name
    path.write_bytes(text.encode(encoding))
    return path


class CsvTests(unittest.TestCase):
    def test_query_export(self):
        out = bl.read(csv_file(
            '"ID","Work Item Type","Title","Assigned To","State","Story Points","Acceptance Criteria"\r\n'
            '"1","User Story","Export, then ""send""","Some One","New","3","<div>Done when\r\nsent</div>"\r\n'
            '"2","Bug","Rounding","","Active","","<div><br></div>"\r\n'))
        first, second = out["items"]
        self.assertEqual(first["title"], 'Export, then "send"')
        self.assertEqual((first["size"], first["acceptance_criteria"]), ("3", True))
        self.assertEqual((second["size"], second["acceptance_criteria"]), ("", False))
        self.assertNotIn("Some One", json.dumps(out))
        self.assertEqual(out["missing_columns"], ["iteration", "area", "tags"])

    def test_missing_columns_are_unknown(self):
        out = bl.read(csv_file("ID;Title\n7;Only a title\n"))
        self.assertIsNone(out["items"][0]["acceptance_criteria"])
        self.assertIn("state", out["missing_columns"])

    def test_tree_query_and_utf16(self):
        out = bl.read(csv_file("ID,Title 1,Title 2\n1,Feature,\n2,,Story\n", "utf-16"))
        self.assertEqual([(i["title"], i["level"], i["parent"]) for i in out["items"]],
                         [("Feature", 1, None), ("Story", 2, "1")])

    def test_refused_files(self):
        with self.assertRaisesRegex(ValueError, "as CSV"):
            bl.read(csv_file("x", name="backlog.xlsx"))
        with self.assertRaisesRegex(ValueError, "no Title column"):
            bl.read(csv_file("a,b\n1,2\n"))


class HookTests(unittest.TestCase):
    def decide(self, tool: str) -> str:
        r = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "guard_ado_writes.py")],
                           input=json.dumps({"tool_name": f"mcp__my-server__{tool}", "tool_input": {}}),
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout else ""

    def test_asks_before_writes(self):
        for tool in ("wit_work_item_write", "wit_work_item_comment_write", "work_capacity_write",
                     "wiki_upsert_page", "repo_create_branch", "wit_update_work_item",
                     "wit_add_work_item_comment", "pipelines_run_pipeline", "wit_something_new"):
            with self.subTest(tool=tool):
                self.assertEqual(self.decide(tool), "ask")

    def test_silent_for_reads(self):
        for tool in ("work", "wit_work_item", "wit_backlog", "wiki", "search_workitem",
                     "wit_get_work_item", "work_list_team_iterations", "repo_list_pull_requests_by_repo"):
            with self.subTest(tool=tool):
                self.assertEqual(self.decide(tool), "")

    def test_matcher(self):
        hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        matcher = re.compile(hooks["hooks"]["PreToolUse"][0]["matcher"])
        for tool in ("mcp__ado__work", "mcp__ado__wit_work_item_write", "mcp__x__wiki_upsert_page"):
            self.assertTrue(matcher.search(tool), tool)
        for tool in ("Bash", "mcp__mail__send_message"):
            self.assertFalse(matcher.search(tool), tool)


class SetupTests(unittest.TestCase):
    def test_enable_and_scaffold(self):
        vault = build_vault(["po"])
        note = kc.find_config(vault)
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
        kc.add_to_raw(raw, module="connector-ado")
        raw["levels"]["ado"] = 3
        kc.validate(raw)
        kc.write_raw(note, raw)
        cfg = kc.load(vault)
        rows = sc.apply(vault, sc.collect(cfg, PLUGIN / "assets" / "vault", []))
        self.assertEqual([r["action"] for r in rows], ["create"])
        text = (vault / cfg.folders["meta"] / "Backlog-connection.md").read_text(encoding="utf-8")
        self.assertIsNone(LEFTOVER.search(text))


class StandInTests(unittest.TestCase):
    def test_read_and_write(self):
        state = Path(tempfile.mkdtemp()) / "state.json"

        def request(number, method, **params):
            return {"jsonrpc": "2.0", "id": number, "method": method, "params": params}

        lines = [request(1, "initialize"), {"jsonrpc": "2.0", "method": "notifications/initialized"},
                 request(2, "tools/list"),
                 request(3, "tools/call", name="wit_work_item_comment_write",
                         arguments={"action": "add", "workItemId": 101, "text": "Agreed."}),
                 request(4, "tools/call", name="wit_work_item_write", arguments={"action": "update"})]
        r = subprocess.run([sys.executable, str(ROOT / "tests" / "standin" / "ado_server.py"), str(state)],
                           input="".join(json.dumps(x) + "\n" for x in lines),
                           capture_output=True, text=True, check=True)
        replies = {x["id"]: x["result"] for x in map(json.loads, r.stdout.splitlines())}
        self.assertEqual(sorted(replies), [1, 2, 3, 4])
        self.assertTrue(replies[4]["isError"])
        self.assertEqual(len(json.loads(state.read_text())["writes"]), 1)


if __name__ == "__main__":
    unittest.main()
