#!/usr/bin/env python3
"""copilot-check — do the plugins work in GitHub Copilot CLI?

Installs every plugin from this folder's marketplace into a throwaway Copilot home, then lets a
scripted stand-in play the model, so no account, key or network model is needed. It checks what
Copilot does with the plugins: install, skill loading and the guard hooks, against the stand-in
servers of tests/standin. It does not check how a
real model follows the skills; that needs a trial run.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKET = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))


# (server name, stand-in, a tool that only reads, a tool that writes)
SERVERS = [("calendar", "calendar_server.py", "list_events", "create_event"),
           ("ado", "ado_server.py", "wit_work_item", "wit_work_item_write"),
           ("wiki", "confluence_server.py", "searchConfluence", "createConfluenceContent")]


class Model:
    """An OpenAI-compatible endpoint that asks for the planned tool calls, one per turn."""

    def __init__(self) -> None:
        self.plan: list[tuple[str, dict]] = []
        self.requests: list[dict] = []
        model = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args) -> None:
                pass

            def do_GET(self) -> None:
                self.reply("application/json", b'{"data": []}')

            def reply(self, kind: str, body: bytes) -> None:
                self.send_response(200)
                self.send_header("content-type", kind)
                self.send_header("content-length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self) -> None:
                request = json.loads(self.rfile.read(int(self.headers["content-length"])))
                done = sum(m["role"] == "tool" for m in request.get("messages", []))
                delta, finish = {"role": "assistant", "content": "done"}, "stop"
                if request.get("tools"):
                    model.requests.append(request)
                    if done < len(model.plan):
                        name, args = model.plan[done]
                        call = {"index": 0, "id": f"call{done}", "type": "function",
                                "function": {"name": name, "arguments": json.dumps(args)}}
                        delta, finish = {"role": "assistant", "tool_calls": [call]}, "tool_calls"
                base = {"id": "x", "created": int(time.time()), "model": "gpt-4.1"}
                usage = {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}
                if not request.get("stream"):
                    choice = {"index": 0, "message": delta, "finish_reason": finish}
                    body = {**base, "object": "chat.completion", "choices": [choice], "usage": usage}
                    self.reply("application/json", json.dumps(body).encode())
                    return
                chunks = [{**base, "object": "chat.completion.chunk", "choices": [c]} for c in (
                    {"index": 0, "delta": delta, "finish_reason": None},
                    {"index": 0, "delta": {}, "finish_reason": finish})]
                chunks[-1]["usage"] = usage
                stream = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
                self.reply("text/event-stream", stream.encode())

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1"


def main() -> int:
    copilot = shutil.which("copilot")
    if not copilot:
        print("copilot is not installed")
        return 1
    failures: list[str] = []

    def expect(ok: bool, what: str) -> None:
        print(("ok      " if ok else "FAILED  ") + what)
        if not ok:
            failures.append(what)

    model = Model()
    with tempfile.TemporaryDirectory() as tmp:
        home, vault = Path(tmp, "home"), Path(tmp, "vault")
        home.mkdir()
        vault.mkdir()
        # a clean environment: nothing of the surrounding session, token or proxy reaches Copilot
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "COPILOT_HOME": str(home / ".copilot"),
               "COPILOT_AUTO_UPDATE": "false", "COPILOT_PROVIDER_BASE_URL": model.url,
               "COPILOT_MODEL": "gpt-4.1", "NO_PROXY": "127.0.0.1"}

        def run(*args: str) -> str:
            r = subprocess.run([copilot, *args], cwd=vault, env=env, stdin=subprocess.DEVNULL, timeout=120,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            if r.returncode:
                failures.append(f"copilot {' '.join(args)}: {r.stdout.strip()[-500:]}")
            return r.stdout

        run("plugin", "marketplace", "add", str(ROOT))
        for plugin in MARKET["plugins"]:
            run("plugin", "install", f"{plugin['name']}@{MARKET['name']}")

        # skill loading: Copilot lists a name bare when it is unique and as plugin:skill when not
        expected = {(p["name"], s.parent.name) for p in MARKET["plugins"]
                    for s in (ROOT / p["source"]).glob("skills/*/SKILL.md")}
        names = [n for _, n in expected]
        listed = {s["name"] for s in json.loads(run("skill", "list", "--json")) if s["source"] == "plugin"}
        wanted = {n if names.count(n) == 1 else f"{p}:{n}" for p, n in expected}
        expect(listed == wanted, f"all {len(wanted)} skills are listed (missing: {sorted(wanted - listed)})")

        # a stand-in for the Obsidian CLI, to see whether a refused call still runs
        cli = vault / "obsidian"
        cli.write_text("#!/bin/sh\ntouch ran-$1\n", encoding="utf-8")
        cli.chmod(0o755)
        model.plan = [("bash", {"command": "./obsidian delete --help", "description": "refused"}),
                      ("bash", {"command": "./obsidian help", "description": "allowed"}),
                      ("skill", {"skill": "asb-core:setup"})]
        run("-p", "go", "--allow-all")
        messages = model.requests[-1]["messages"] if model.requests else []
        results = [str(m["content"]) for m in messages if m["role"] == "tool"]
        results += [""] * (3 - len(results))
        expect(not (vault / "ran-delete").exists() and "no flags" in results[0],
               "the Obsidian guard refuses a dangerous call and says why")
        expect((vault / "ran-help").exists(), "the Obsidian guard lets a harmless call through")
        expect(any("Paths: " in str(m["content"]) and "Vault root" in str(m["content"]) for m in messages),
               "a skill loads with the line that resolves its paths")

        # guards of the connectors: reading goes through, writing asks, and here nobody can answer
        config = Path(tmp, "mcp.json")
        config.write_text(json.dumps({"mcpServers": {
            name: {"type": "local", "command": sys.executable, "tools": ["*"],
                   "args": [str(ROOT / "tests" / "standin" / script), str(Path(tmp, f"{name}.json"))]}
            for name, script, _, _ in SERVERS}}), encoding="utf-8")
        model.plan = [(f"{name}-{tool}", {}) for name, _, read, write in SERVERS for tool in (read, write)]
        model.requests.clear()
        run("-p", "go", "--allow-all", "--additional-mcp-config", f"@{config}")
        messages = model.requests[-1]["messages"] if model.requests else []
        results = [str(m["content"]) for m in messages if m["role"] == "tool"]
        results += [""] * (len(model.plan) - len(results))
        for (tool, _), result, writes in zip(model.plan, results, [False, True] * len(SERVERS)):
            asked = "preToolUse hook" in result
            expect(bool(result) and "does not exist" not in result and asked == writes,
                   f"{tool} {'is held for a yes' if writes else 'runs without a question'}")

        # in Autopilot Copilot answers a question itself, so a write must be refused outright
        model.plan = [(f"{name}-{write}", {}) for name, _, _, write in SERVERS]
        model.requests.clear()
        run("-p", "go", "--allow-all", "--autopilot", "--max-autopilot-continues", "1",
            "--additional-mcp-config", f"@{config}")
        messages = model.requests[-1]["messages"] if model.requests else []
        results = [str(m["content"]) for m in messages if m["role"] == "tool"]
        results += [""] * (len(model.plan) - len(results))
        for (tool, _), result in zip(model.plan, results):
            expect("in Autopilot" in result, f"{tool} is refused in Autopilot")

    model.server.shutdown()
    for failure in failures:
        print(f"failed: {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
