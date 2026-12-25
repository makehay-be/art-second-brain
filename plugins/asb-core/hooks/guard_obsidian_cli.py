#!/usr/bin/env python3
"""guard_obsidian_cli — PreToolUse hook on Bash.

Blocks the Obsidian CLI failure modes that lose data. The CLI has NO flags:
every argument is key=value. Anything else is ignored, after which a mutating
command falls back to the note that is ACTIVE in Obsidian:

    obsidian delete --help   ->  deletes the open note
    obsidian create --help   ->  creates an empty Untitled.md

Judges each command segment separately, so `obsidian … ; ls -la` is not
blocked for the -la of ls.

Fails OPEN: on doubt, a parse error or an unknown shape, the command runs.
A guard that blocks legitimate work is worse than no guard.
Block = a JSON "deny" with the reason on stdout: Claude Code and GitHub Copilot both
show it to the model (Copilot drops the stderr text of an exit code 2).
"""

import json
import re
import shlex
import sys

MUTATING = {
    "delete", "move", "rename", "append", "prepend",
    "property:set", "property:remove", "create",
}
SPLIT = re.compile(r"(?:\|\||&&|[;|\n])")


def segments(cmd):
    return [s.strip() for s in SPLIT.split(cmd) if s.strip()]


def obsidian_index(tokens):
    """Index of the obsidian executable if this segment calls it, else None."""
    for i, t in enumerate(tokens):
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            continue  # environment prefix (FOO=bar obsidian …)
        return i if t.rsplit("/", 1)[-1] == "obsidian" else None
    return None


def block(*lines):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": "\n".join(lines),
    }}))
    sys.exit(0)


def main():
    try:
        data = json.load(sys.stdin)
        cmd = (data.get("tool_input") or {}).get("command") or ""
    except Exception:
        sys.exit(0)

    for seg in segments(cmd):
        try:
            tokens = shlex.split(seg)
        except ValueError:
            continue
        i = obsidian_index(tokens)
        if i is None:
            continue
        args = tokens[i + 1:]

        flags = [a for a in args if re.match(r"^--?[A-Za-z]", a)]
        if flags:
            block(
                f"BLOCKED: the Obsidian CLI has no flags, but got: {' '.join(flags)}",
                "Every argument is key=value. An ignored flag makes a mutating command fall back",
                "to the note that is open in Obsidian (`obsidian delete --help` deletes it).",
                "For syntax, run a bare `obsidian help` or `obsidian help <command>`.",
            )
        if not args:
            continue
        verb = args[0]
        if verb in MUTATING and not any(a.startswith(("file=", "path=")) for a in args[1:]):
            block(
                f"BLOCKED: '{verb}' without an explicit 'file=' or 'path='.",
                "Without a target the CLI falls back to the note that is open in Obsidian.",
            )
        if verb == "delete" and any(a == "permanent" or a.startswith("permanent=") for a in args[1:]):
            block(
                "BLOCKED: 'permanent' bypasses the trash. Leave it out, or let the user delete it.",
            )
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
