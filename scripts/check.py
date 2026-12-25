#!/usr/bin/env python3
"""check — runs every check of this repository, side by side.

    check.py               run all checks; a missing command line tool is
                           reported and its check skipped
    check.py --require-all a missing tool counts as a failure (used by CI)

Used by the pre-push hook and by CI, so both check the same things. It checks
the files in the working folder, uncommitted changes included.
Exit code 1 when a check fails.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALL = {
    "claude": "npm install -g @anthropic-ai/claude-code",
    "openspec": "npm install -g @fission-ai/openspec",
    "copilot": "npm install -g @github/copilot",
}


def checks() -> list[tuple[str, list[str]]]:
    py = sys.executable
    plugins = sorted(p.parent.parent for p in ROOT.glob("plugins/*/.claude-plugin/plugin.json"))
    return [
        ("lint-leaks", [py, "scripts/lint-leaks.py"]),
        ("twins", [py, "scripts/build.py", "--check"]),
        ("unit tests", [py, "-m", "unittest", "discover", "tests"]),
        ("openspec", ["openspec", "validate", "--all", "--strict"]),
        ("copilot", ["copilot", "scripts/copilot-check.py"]),
        ("marketplace", ["claude", "plugin", "validate", "--strict", "."]),
        *((p.name, ["claude", "plugin", "validate", "--strict", str(p.relative_to(ROOT))]) for p in plugins),
    ]


def run(check: tuple[str, list[str]]) -> tuple[str, str, str]:
    """(name, ok | failed | missing, output)"""
    name, cmd = check
    if not shutil.which(cmd[0]):
        return name, "missing", f"'{cmd[0]}' is not installed: {INSTALL[cmd[0]]}"
    env = {**os.environ, "OPENSPEC_TELEMETRY": "0", "NO_COLOR": "1"}
    if name == "copilot":  # the script drives the tool; it is listed by the tool so a missing one is reported
        cmd = [sys.executable, *cmd[1:]]
    r = subprocess.run(cmd, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    return name, "ok" if r.returncode == 0 else "failed", r.stdout.strip()


def main(argv: list[str]) -> int:
    require_all = "--require-all" in argv
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        results = list(pool.map(run, checks()))
    bad = 0
    for name, state, output in results:
        print(f"{state:8}{name}")
        if state == "failed" or (state == "missing" and require_all):
            bad += 1
            print("\n".join(f"        {line}" for line in output.split("\n")))
    skipped = sorted({output for _, state, output in results if state == "missing"})
    if skipped and not require_all:
        print("\nNot checked:\n" + "\n".join(f"  {s}" for s in skipped))
    if any(name == "lint-leaks" and "no private pattern file" in output for name, _, output in results):
        print("\nlint-leaks ran without a private pattern file: names are not checked (see MAINTENANCE.md).")
    done = sum(state != "missing" for _, state, _ in results)
    print(f"\ncheck: {bad} failed, {done} of {len(results)} checks run.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
