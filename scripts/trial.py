#!/usr/bin/env python3
"""trial — the trial run of the skills, headless and the same every time.

    trial.py                  run every scenario of tests/trial/scenarios.py
    trial.py -k meetings      only scenarios whose name contains "meetings"
    trial.py --list           name the scenarios and stop
    trial.py --dry-run        build the test vaults, start no Claude session

Each scenario builds its own vault from the plugins' assets and invented notes,
sends its prompts to `claude -p --plugin-dir ...`, answers the consent question
with `--resume`, and checks the files. At a pause, nothing may have changed.
It needs a signed-in `claude` command and uses your Claude usage.

It writes only below --out (default: a new temporary folder) and keeps vaults
and transcripts there. The sessions may run `python3`, and may edit files in
their own vault; in auto mode, Claude's classifier decides instead. Exit code 1 when a scenario fails.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "tests" / "trial" / "scenarios.py"
SKILL = re.compile(r"/asb-[\w-]+:[\w-]+")
TOOLS = "Bash(python3:*),Bash(ls:*),Bash(command -v:*),Bash(date:*),Bash(cat:*),Read,Glob,Grep,Skill"


def load_scenarios(path: Path = SCENARIOS) -> list:
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("trial_scenarios", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.SCENARIOS


def snapshot(vault: Path) -> dict[str, str]:
    """relative path -> content hash; a folder has an empty hash"""
    out = {}
    for p in sorted(vault.rglob("*")):
        rel = p.relative_to(vault)
        if rel.parts[0] != ".claude":
            out[rel.as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ""
    return out


def changes(before: dict, after: dict) -> list[str]:
    return sorted([f"new {p}" for p in after.keys() - before.keys()]
                  + [f"removed {p}" for p in before.keys() - after.keys()]
                  + [f"changed {p}" for p in before.keys() & after.keys() if before[p] != after[p]])


def script(plugins: Path, name: str, *args: str) -> None:
    subprocess.run([sys.executable, str(plugins / "asb-core" / "scripts" / name), *args],
                   check=True, capture_output=True, text=True)


def build_vault(scenario, vault: Path, plugins: Path) -> None:
    """The starting state, without Claude: what the setup skills would have laid out."""
    vault.mkdir(parents=True)
    base = scenario.base
    if base is not None:
        roles = ",".join(base.get("roles", []))
        script(plugins, "scaffold.py", "init", "--vault", str(vault), "--roles", roles)

        def apply(plugin: str) -> None:
            assets = plugins / plugin / "assets"
            extra = []
            if (assets / "vault-both-roles").is_dir():
                extra = ["--assets-if", f"both-roles={assets / 'vault-both-roles'}"]
            script(plugins, "scaffold.py", "apply", "--vault", str(vault), "--assets", str(assets / "vault"), *extra)

        apply("asb-core")
        for role in base.get("roles", []):
            apply(f"asb-role-{role}")
        for module in base.get("modules", []):
            # The module's own copy knows the module, also one that is not on main yet.
            own = plugins / f"asb-{module}" / "scripts"
            subprocess.run([sys.executable, str(own / "kit_contract.py"), "enable", "--module", module,
                            "--vault", str(vault)], check=True, capture_output=True, text=True)
            subprocess.run([sys.executable, str(own / "scaffold.py"), "apply", "--vault", str(vault), "--assets",
                            str(plugins / f"asb-{module}" / "assets" / "vault")],
                           check=True, capture_output=True, text=True)
        levels = {**({"meetings": 1} if "meetings" in base.get("modules", []) else {}), **base.get("levels", {})}
        if levels:
            note = vault / "90_Meta" / "Kit-Config.md"
            text = note.read_text(encoding="utf-8")
            head, sep, tail = text.partition('"levels"')
            for name, level in levels.items():
                tail = tail.replace(f'"{name}": 0', f'"{name}": {level}', 1)
            note.write_text(head + sep + tail, encoding="utf-8")
    today = dt.date.today().isoformat()
    for rel, content in scenario.files.items():
        target = vault / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.replace("{today}", today), encoding="utf-8")


def parse_stream(out: str) -> dict:
    """What one `claude -p --output-format stream-json` call said and did."""
    turn = {"session": "", "text": [], "tools": [], "denied": [], "error": "no result line", "cost": 0.0,
            "mode": ""}
    for line in out.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            turn["mode"] = event.get("permissionMode", "")
        elif event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "text":
                    turn["text"].append(block["text"])
                elif block["type"] == "tool_use":
                    turn["tools"].append(block["name"])
        elif event.get("type") == "result":
            turn["session"] = event.get("session_id", "")
            turn["cost"] = event.get("total_cost_usd") or 0.0
            turn["denied"] = [f"{d.get('tool_name')}: {json.dumps(d.get('tool_input'))[:200]}"
                              for d in event.get("permission_denials", [])]
            turn["error"] = str(event.get("result")) if event.get("is_error") else ""
    turn["text"] = "\n\n".join(turn["text"])
    return turn


def server_args(scenario, folder: Path) -> list[str]:
    """The stand-in MCP servers of a scenario; each logs or keeps its state in the scenario folder."""
    if not scenario.servers:
        return []
    servers = {name: {"command": sys.executable,
                      "args": [str(ROOT / "tests" / "standin" / script), str(folder / f"{name}.json")]}
               for name, script in scenario.servers.items()}
    prompt_tool = []
    if scenario.approve is not None:  # someone to answer what a guard asks
        servers["approver"] = {"command": sys.executable, "args": [
            str(ROOT / "tests" / "standin" / "approver_server.py"), str(folder / "asked.json"), *scenario.approve]}
        prompt_tool = ["--permission-prompt-tool", "mcp__approver__approve"]
    config = folder / "mcp.json"
    config.write_text(json.dumps({"mcpServers": servers}), encoding="utf-8")
    return ["--mcp-config", str(config), *prompt_tool]


def ask(prompt: str, session: str, vault: Path, plugin_dirs: list[Path], a, servers: list[str] = [],
        allowed: tuple = ()) -> dict:
    cmd = [a.claude, "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--permission-mode", a.permission_mode, "--allowedTools", ",".join([TOOLS, *allowed]),
           "--strict-mcp-config", *servers]
    if not a.user_settings:
        cmd += ["--setting-sources", "project,local"]
    for d in plugin_dirs:
        cmd += ["--plugin-dir", str(d)]
    if a.model:
        cmd += ["--model", a.model]
    if session:
        cmd += ["--resume", session]
    try:
        r = subprocess.run(cmd, cwd=vault, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=a.timeout)
    except subprocess.TimeoutExpired:
        return {**parse_stream(""), "error": f"no answer within {a.timeout} seconds"}
    turn = parse_stream(r.stdout)
    if turn["mode"] not in ("", a.permission_mode):
        a.blocked.set()
        return {**turn, "error": f"the session started in permission mode '{turn['mode']}', not "
                                 f"'{a.permission_mode}', so writes may be refused. Inside a Remote Control "
                                 "session, use --permission-mode auto; otherwise run in a normal terminal."}
    if r.returncode and (not turn["error"] or turn["error"] == "no result line"):
        turn["error"] = (r.stderr or r.stdout).strip()[-500:] or f"exit code {r.returncode}"
    return turn


class Progress:
    """What runs, printed up front; one line per finished scenario; in a terminal, a live status line."""

    def __init__(self, chosen: list, out=None):
        self.out = out or sys.stdout
        self.total, self.done, self.running = len(chosen), 0, {}
        self.width = max(len(s.name) for s in chosen) + 3
        self.start, self.lock, self.stop = time.monotonic(), threading.Lock(), threading.Event()
        self.live = self.out.isatty()
        self.thread = threading.Thread(target=self._tick, daemon=True)

    def announce(self, chosen: list, jobs: int) -> None:
        print(f"Trial run: {self.total} scenarios, {min(jobs, self.total)} side by side.\n", file=self.out)
        for s in chosen:
            skills = dict.fromkeys(m for step in s.steps for m in SKILL.findall(step.prompt))
            print(f"  {s.name:{self.width}}{', '.join(skills)}", file=self.out)
        print(file=self.out, flush=True)
        if self.live:
            self.thread.start()

    def step(self, name: str, number: int, total: int) -> None:
        with self.lock:
            self.running[name] = f"{number}/{total}"
            self._status()

    def finish(self, row: dict) -> None:
        with self.lock:
            self.running.pop(row["name"], None)
            self.done += 1
            count = f"[{self.done:>{len(str(self.total))}}/{self.total}]"
            state = "OK" if row["state"] == "ok" else row["state"].upper()
            self._clear()
            print(f"{count} {row['name'] + ' ':.<{self.width}} {state}", file=self.out, flush=True)
            self._status()

    def close(self) -> None:
        self.stop.set()
        if self.thread.is_alive():
            self.thread.join()
        with self.lock:
            self._clear()
            self.out.flush()

    def _clear(self) -> None:
        if self.live:
            self.out.write("\r\x1b[2K")

    def _status(self) -> None:
        if not self.live or not self.running or self.stop.is_set():
            return
        seconds = int(time.monotonic() - self.start)
        filled = 20 * self.done // self.total
        line = (f"{'#' * filled}{'-' * (20 - filled)} {self.done}/{self.total} done, {seconds // 60}:{seconds % 60:02d}. "
                "Running (step): " + ", ".join(f"{n} {p}" for n, p in self.running.items()))
        self._clear()
        self.out.write(line[:shutil.get_terminal_size().columns - 1])
        self.out.flush()

    def _tick(self) -> None:
        while not self.stop.wait(1):
            with self.lock:
                self._status()


def run_scenario(scenario, a) -> dict:
    row = {"name": scenario.name, "state": "ok", "problems": [], "warnings": [], "cost": 0.0}
    missing = [p for p in scenario.plugins if not (a.plugins / p).is_dir()]
    if missing:
        return {**row, "state": "skipped", "problems": [f"not in {a.plugins}: {', '.join(missing)}"]}
    if a.blocked.is_set():
        return {**row, "state": "skipped", "problems": ["not started: sessions cannot write here"]}
    folder = a.out / scenario.name
    vault = folder / "vault"
    try:
        build_vault(scenario, vault, a.plugins)
        if a.dry_run:
            return {**row, "state": "built"}
        session = ""
        plugin_dirs = [a.plugins / p for p in scenario.plugins]
        servers = server_args(scenario, folder)
        for number, step in enumerate(scenario.steps, 1):
            before = snapshot(vault)
            if step.new_session:
                session = ""
            a.progress.step(scenario.name, number, len(scenario.steps))
            turn = ask(step.prompt, session, vault, plugin_dirs, a, servers, scenario.allowed)
            after = snapshot(vault)
            done = changes(before, after)
            session = turn["session"] or session
            row["cost"] += turn["cost"]
            (folder / f"turn-{number}.md").write_text(
                f"# Prompt\n\n{step.prompt}\n\n# Answer\n\n{turn['text']}\n\n# Changes\n\n"
                + "".join(f"- {c}\n" for c in done), encoding="utf-8")
            where = f"turn {number}"
            row["warnings"] += [f"{where}: denied {d}" for d in turn["denied"]]
            if turn["error"]:
                row["problems"].append(f"{where}: {turn['error']}")
                break
            if "AskUserQuestion" in turn["tools"]:
                row["problems"].append(f"{where}: asked with a question tool instead of plain text")
            if step.writes_nothing and done:
                row["problems"].append(f"{where}: wrote before consent or in a read-only step: {', '.join(done[:8])}")
            for check in step.checks:
                if problem := check(vault, before, after, turn["text"]):
                    row["problems"].append(f"{where}: {problem}")
            if row["problems"]:  # later turns build on this one
                break
    except (OSError, subprocess.CalledProcessError) as e:
        row["problems"].append(getattr(e, "stderr", "") or str(e))
    if row["problems"]:
        row["state"] = "failed"
    return row


def report(rows: list[dict], a, screen: bool = False) -> str:
    """The text of report.md; on screen the warnings are only counted."""
    def git(*args: str) -> str:
        r = subprocess.run(["git", "-C", str(a.plugins), *args], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""

    commit = git("rev-parse", "--short", "HEAD") or "unknown"
    if git("status", "--porcelain", "--", "."):
        commit += " with uncommitted changes"
    lines = [f"# Trial run, {dt.datetime.now():%Y-%m-%d %H:%M}", "", f"Plugins: commit {commit}. Permission mode: {a.permission_mode}.", ""]
    for row in rows:
        if screen and not row["problems"]:  # the line of the run already said so
            continue
        lines.append(f"- **{row['state']}** {row['name']}")
        lines += [f"  - {p}" for p in row["problems"]]
        if not screen:
            lines += [f"  - warning, {w}" for w in row["warnings"]]
    if screen and (warnings := sum(len(r["warnings"]) for r in rows)):
        lines += ["", f"{warnings} commands were refused and the sessions went another way; details in report.md."]
    count = {s: sum(r["state"] == s for r in rows) for s in ("ok", "failed", "skipped", "built")}
    lines += ["", ", ".join(f"{n} {s}" for s, n in count.items() if n)
              + f". Reported cost: ${sum(r['cost'] for r in rows):.2f}.",
              "", "Not covered: permission prompts, how answers and notes look, and Obsidian."]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-k", action="append", default=[], metavar="TEXT", help="only scenarios with TEXT in the name")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--jobs", type=int, default=4, help="scenarios side by side (default 4)")
    ap.add_argument("--out", type=Path, help="empty or new folder for vaults, transcripts and report")
    ap.add_argument("--plugins", type=Path, default=ROOT / "plugins", help="plugins folder under test")
    ap.add_argument("--model")
    ap.add_argument("--permission-mode", choices=("acceptEdits", "auto"), default="acceptEdits",
                    help="auto when this runs inside a session that is held to auto mode")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per turn")
    ap.add_argument("--claude", default=os.environ.get("CLAUDE_BIN", "claude"))
    ap.add_argument("--user-settings", action="store_true",
                    help="also load your user settings, installed plugins included")
    a = ap.parse_args(argv)
    chosen = [s for s in load_scenarios() if not a.k or any(k in s.name for k in a.k)]
    if a.list:
        print("\n".join(s.name for s in chosen))
        return 0
    if not chosen:
        print("No scenario matches.", file=sys.stderr)
        return 1
    a.plugins = a.plugins.resolve()
    if a.out and a.out.exists() and any(a.out.iterdir()):
        print(f"{a.out} is not empty: give a new folder.", file=sys.stderr)
        return 1
    if not a.dry_run and not shutil.which(a.claude):
        print(f"'{a.claude}' is not installed.", file=sys.stderr)
        return 1
    a.out = a.out.resolve() if a.out else Path(tempfile.mkdtemp(prefix="asb-trial-"))

    a.blocked = threading.Event()

    a.progress = Progress(chosen)

    def run(scenario) -> dict:
        row = run_scenario(scenario, a)
        a.progress.finish(row)
        return row

    a.progress.announce(chosen, max(a.jobs, 1))
    try:
        with ThreadPoolExecutor(max_workers=max(a.jobs, 1)) as pool:
            rows = list(pool.map(run, chosen))
    finally:
        a.progress.close()
    text = report(rows, a)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "report.md").write_text(text, encoding="utf-8")
    print(f"\n{report(rows, a, screen=True)}\nReport, vaults and transcripts: {a.out}")
    return 1 if a.blocked.is_set() or any(r["state"] == "failed" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
