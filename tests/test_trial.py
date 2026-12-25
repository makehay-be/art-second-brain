"""Tests for the trial run script, with a stand-in for `claude`. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import trial  # noqa: E402

SCENARIOS = trial.load_scenarios()

# Writes what FILES says (relative path -> text) and answers like stream-json.
FAKE = """#!{python}
import json, pathlib
print(json.dumps({{"type": "system", "subtype": "init", "permissionMode": {mode!r}}}))
for rel, text in {files!r}.items():
    pathlib.Path(rel).write_text(text, encoding="utf-8")
print(json.dumps({{"type": "assistant", "message": {{"content": [{{"type": "text", "text": "Done?"}}]}}}}))
print(json.dumps({{"type": "result", "session_id": "s1", "is_error": False, "permission_denials": []}}))
"""


def run(name: str, files: dict[str, str], mode: str = "acceptEdits") -> tuple[int, str]:
    tmp = Path(tempfile.mkdtemp())
    fake = tmp / "claude"
    fake.write_text(FAKE.format(python=sys.executable, files=files, mode=mode), encoding="utf-8")
    fake.chmod(0o755)
    with contextlib.redirect_stdout(io.StringIO()):
        code = trial.main(["-k", name, "--claude", str(fake), "--out", str(tmp / "out")])
    return code, (tmp / "out" / "report.md").read_text(encoding="utf-8")


class TrialTests(unittest.TestCase):
    def test_every_vault_builds_and_no_writing_step_passes_untouched(self):
        for scenario in SCENARIOS:
            if any(not (ROOT / "plugins" / p).is_dir() for p in scenario.plugins):
                continue
            with self.subTest(scenario=scenario.name):
                vault = Path(tempfile.mkdtemp()) / "vault"
                trial.build_vault(scenario, vault, ROOT / "plugins")
                state = trial.snapshot(vault)
                for step in scenario.steps:
                    if not step.writes_nothing:
                        self.assertTrue(any(check(vault, state, state, "") for check in step.checks),
                                        "a writing step needs a check that fails when nothing was written")

    @unittest.skipIf(sys.platform == "win32", "the stand-in is a script with a shebang line")
    def test_expected_files_pass(self):
        code, text = run("capture", {"00_Inbox/Booking patterns.md":
                                     "---\ntype: reference\nsource: https://example.org/slot-booking\n---\n"})
        self.assertEqual(code, 0, text)
        self.assertIn("**ok** capture", text)

    @unittest.skipIf(sys.platform == "win32", "the stand-in is a script with a shebang line")
    def test_writing_before_consent_fails(self):
        code, text = run("new-project", {"10_Projects/early.md": "too soon\n"})
        self.assertEqual(code, 1, text)
        self.assertIn("wrote before consent", text)
        self.assertIn("new 10_Projects/early.md", text)

    @unittest.skipIf(sys.platform == "win32", "the stand-in is a script with a shebang line")
    def test_another_permission_mode_stops_the_run(self):
        code, text = run("capture", {}, mode="default")
        self.assertEqual(code, 1, text)
        self.assertIn("permission mode 'default'", text)

    def test_output_announces_first_and_ends_each_line_with_the_result(self):
        class Terminal(io.StringIO):
            def isatty(self):
                return True

        step = SimpleNamespace(prompt="/asb-core:capture a thought")
        chosen = [SimpleNamespace(name="capture", steps=[step])]
        out = Terminal()
        progress = trial.Progress(chosen, out)
        progress.announce(chosen, 4)
        progress.step("capture", 1, 1)
        progress.finish({"name": "capture", "state": "ok"})
        progress.close()
        text = out.getvalue()
        self.assertLess(text.index("/asb-core:capture"), text.index("Running (step): capture 1/1"))
        self.assertRegex(text, r"\[1/1\] capture \.+ OK\n")

    def test_screen_only_counts_the_warnings(self):
        rows = [{"name": "capture", "state": "ok", "problems": [], "warnings": ["turn 1: denied Bash: x"], "cost": 0}]
        a = SimpleNamespace(plugins=ROOT / "plugins", permission_mode="acceptEdits")
        self.assertIn("denied Bash: x", trial.report(rows, a))
        screen = trial.report(rows, a, screen=True)
        self.assertNotIn("denied Bash", screen)
        self.assertIn("1 commands were refused", screen)


if __name__ == "__main__":
    unittest.main()
