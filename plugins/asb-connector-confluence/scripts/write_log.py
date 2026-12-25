#!/usr/bin/env python3
"""write_log — one audit line per write to an external system.

    write_log.py --system NAME --action TEXT [--vault DIR]
        Appends a line to Connector-log.md in the meta folder.

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_contract as kc  # noqa: E402

LOG_NOTE = "Connector-log.md"


def append(vault: Path, cfg: kc.Config, system: str, action: str, now: dt.datetime) -> Path:
    note = vault / cfg.folders["meta"] / LOG_NOTE
    if not note.exists():
        note.parent.mkdir(parents=True, exist_ok=True)
        today = now.date().isoformat()
        note.write_text(
            f'---\n{cfg.field_name("title")}: "Connector log"\n'
            f'{cfg.field_name("type")}: {cfg.value("type", "reference")}\n'
            f'{cfg.field_name("status")}: {cfg.value("status", "active")}\n'
            f'{cfg.field_name("created")}: {today}\n{cfg.field_name("updated")}: {today}\n'
            f'{cfg.field_name("tags")}:\n  - meta\n---\n\n# Connector log\n\n'
            "One line per write to an external system.\n\n", encoding="utf-8")
    line = f"- {now:%Y-%m-%d %H:%M} · {' '.join(system.split())} · {' '.join(action.split())}\n"
    text = note.read_text(encoding="utf-8")
    head, sep, body = text.partition("\n---\n")
    stamp = f"{cfg.field_name('updated')}:"
    head = "\n".join(f"{stamp} {now:%Y-%m-%d}" if row.startswith(stamp) else row for row in head.split("\n"))
    text = head + sep + body
    note.write_text(text + ("" if text.endswith("\n") else "\n") + line, encoding="utf-8")
    return note


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--system", required=True)
    ap.add_argument("--action", required=True)
    ap.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        note = append(vault, kc.load(vault), a.system, a.action, dt.datetime.now())
        print(note.relative_to(vault).as_posix())
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
