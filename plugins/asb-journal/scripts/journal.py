#!/usr/bin/env python3
"""journal — the deterministic parts of the journal skills.

    journal.py new [--date YYYY-MM-DD] [--weekly] [--vault DIR]
        Creates the daily or weekly note from the vault's template. Never overwrites.
    journal.py collect [--date YYYY-MM-DD] [--week] [--vault DIR]
        Lists open markers up to the given day as JSON. With --week, only the
        actions reach back further; other markers are limited to that ISO week.
    journal.py next-op CONTEXT [--vault DIR]
        Prints the next free open-point code, OP-<CONTEXT>-<NR>.

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_contract as kc  # noqa: E402

DAY_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})$")
WEEK_RE = re.compile(r"^(\d{4})-W(\d{2})$")


def patterns(cfg: kc.Config) -> tuple[re.Pattern, re.Pattern, dict[str, str]]:
    """(open action line, other marker line, letter -> marker name) for this vault."""
    names = {letter: name for name, letter in cfg.markers.items()}
    action = re.escape(cfg.markers["action"])
    fact = re.escape(cfg.markers["fact"])
    others = "|".join(re.escape(v) for k, v in cfg.markers.items() if k not in ("action", "fact"))
    return (re.compile(rf"^\s*- \[[ /]\] .*?(?<!\S)#({action})(?!\S)"),
            re.compile(rf"^\s*- #({others}|{fact}(?:/[a-z-]+)?)(?!\S)"), names)


def week_name(day: dt.date) -> str:
    year, week, _ = day.isocalendar()
    return f"{year}-W{week:02d}"


def note_path(vault: Path, cfg: kc.Config, day: dt.date, weekly: bool) -> Path:
    base = vault / cfg.folders["journal"]
    if weekly:
        return base / str(day.isocalendar()[0]) / f"{week_name(day)}.md"
    return base / f"{day:%Y}" / f"{day:%Y-%m}" / f"{day.isoformat()}.md"


def new_note(vault: Path, cfg: kc.Config, day: dt.date, weekly: bool) -> dict:
    target = note_path(vault, cfg, day, weekly)
    row = {"path": str(target.relative_to(vault)), "action": "keep"}
    if target.exists():
        return row
    name = "_tmpl-weekly.md" if weekly else "_tmpl-daily.md"
    template = vault / cfg.folders["meta"] / "Templates" / name
    if not template.is_file():
        raise kc.ContractError(f"template {template} is missing; run /asb-journal:setup")
    stamped = {cfg.field_name("created"), cfg.field_name("updated")}
    if weekly:
        day = day - dt.timedelta(days=day.weekday())
    text = template.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    text = "\n".join(f"{key}: {today}" if (key := line.partition(":")[0]) in stamped else line
                     for line in text.split("\n"))
    for old, new in (("{{title}}", target.stem), ("{{date:GGGG-[W]WW}}", week_name(day)),
                     ("{{date:YYYY-MM-DD}}", day.isoformat()), ("{{date}}", day.isoformat())):
        text = text.replace(old, new)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return {**row, "action": "create"}


def journal_notes(vault: Path, cfg: kc.Config):
    """(first day, path) of every daily and weekly note, oldest first."""
    found = []
    for path in (vault / cfg.folders["journal"]).rglob("*.md"):
        if DAY_RE.match(path.stem):
            day = dt.date.fromisoformat(path.stem)
        elif m := WEEK_RE.match(path.stem):
            day = dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
        else:
            continue
        found.append((day, path))
    return sorted(found)


def collect(vault: Path, cfg: kc.Config, until: dt.date, week_only: bool) -> list[dict]:
    monday = until - dt.timedelta(days=until.weekday())
    if week_only:
        until = monday + dt.timedelta(days=6)
    action_re, marker_re, names = patterns(cfg)
    rows = []
    for day, path in journal_notes(vault, cfg):
        if day > until:
            continue
        fenced = False
        for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            m = action_re.match(line)
            if not m:
                m = marker_re.match(line)
                if not m or "\u2716" in line or (week_only and day < monday):
                    continue
            letter, _, subtype = m.group(1).partition("/")
            rows.append({"marker": names[letter], "letter": letter, "subtype": subtype or None, "date": day.isoformat(),
                         "path": str(path.relative_to(vault)), "line": n, "text": line.strip()})
    return rows


def next_op(vault: Path, context: str) -> str:
    context = context.upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9]*(-[A-Z0-9]+)*", context):
        raise kc.ContractError(f"'{context}' is not a valid open-point context (letters, digits, hyphens)")
    pattern = re.compile(rf"\bOP-{re.escape(context)}-(\d+)\b")
    highest = 0
    for path in vault.rglob("*.md"):
        if any(part.startswith(".") for part in path.relative_to(vault).parts):
            continue
        for m in pattern.finditer(path.read_text(encoding="utf-8", errors="replace")):
            highest = max(highest, int(m.group(1)))
    return f"OP-{context}-{highest + 1}"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    new = sub.add_parser("new")
    new.add_argument("--weekly", action="store_true")
    col = sub.add_parser("collect")
    col.add_argument("--week", action="store_true")
    op = sub.add_parser("next-op")
    op.add_argument("context")
    for p in (new, col):
        p.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    for p in (new, col, op):
        p.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if not cfg.enabled("journal"):
            raise kc.ContractError("module 'journal' is not enabled. Run /asb-journal:setup first.")
        if a.cmd == "new":
            print(json.dumps(new_note(vault, cfg, a.date, a.weekly), indent=2))
        elif a.cmd == "collect":
            print(json.dumps(collect(vault, cfg, a.date, a.week), indent=2))
        else:
            print(next_op(vault, a.context))
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
