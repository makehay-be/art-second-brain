#!/usr/bin/env python3
"""ledger — the account tree laid over the projects and areas.

    ledger.py overview [--vault DIR]
        The tree, the projects and areas per account, and those without one, as JSON.
    ledger.py assign --note NAME --account NUMBER [--write] [--vault DIR]
        The account of a project or area. Only --write changes the note.

The tree is the table under `## Accounts` in the Ledger note of the meta folder.
The account of a note is its frontmatter field `ledger`, or that of the nearest
hub note above it.

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import datetime as dt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_contract as kc  # noqa: E402
from targets import Targets  # noqa: E402

MODULE = "ledger"
NOTE = "Ledger.md"
FIELD = "ledger"
NUMBER_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]*")
SHARE_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*%?")


def read_tree(vault: Path, cfg: kc.Config) -> tuple[dict[str, dict], list[str]]:
    """Accounts by number, in the order of the table, and what is wrong in it."""
    note = vault / cfg.folders["meta"] / NOTE
    if not note.is_file():
        raise kc.ContractError(f"{note} is missing; run /asb-ledger:setup")
    tree: dict[str, dict] = {}
    problems: list[str] = []
    inside = header = False
    for n, line in enumerate(note.read_text(encoding="utf-8").split("\n"), 1):
        if line.startswith("## "):
            inside, header = line[3:].strip().lower() == "accounts", False
            continue
        if not inside or not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(c and set(c) <= set("-: ") for c in cells):
            header = True
            continue
        if not header or not any(cells):
            continue
        number, name, parent, low, high = (cells + [""] * 5)[:5]
        where = f"Ledger, line {n}"
        if not NUMBER_RE.fullmatch(number):
            problems.append(f"{where}: '{number}' is not an account number (letters, digits, dots, hyphens)")
            continue
        if number in tree:
            problems.append(f"{where}: account {number} is listed twice, only the first line counts")
            continue
        shares = {}
        for key, cell in (("min", low), ("max", high)):
            m = SHARE_RE.fullmatch(cell)
            if cell and not m:
                problems.append(f"{where}: '{cell}' is not a percentage")
            shares[key] = float(m.group(1).replace(",", ".")) if m else None
        if None not in shares.values() and shares["min"] > shares["max"]:
            problems.append(f"{where}: the smallest share is above the largest")
        tree[number] = {"account": number, "name": name, "parent": parent, **shares}
    for number, row in tree.items():
        if row["parent"] and row["parent"] not in tree:
            problems.append(f"Ledger: parent {row['parent']} of account {number} does not exist")
            row["parent"] = ""
    for number, row in tree.items():
        seen, up = {number}, row["parent"]
        while up:
            if up in seen:
                problems.append(f"Ledger: the parents of account {number} form a circle")
                row["parent"] = ""
                break
            seen.add(up)
            up = tree[up]["parent"]
    return tree, problems


def chain(tree: dict[str, dict], number: str) -> list[str]:
    """The account and every account above it."""
    out = []
    while number in tree:
        out.append(number)
        number = tree[number]["parent"]
    return out


def totals(tree: dict[str, dict], own: dict[str, int], worked: int) -> list[dict]:
    """One row per account that has time or a guardrail; an account includes those below it."""
    with_below = dict.fromkeys(tree, 0)
    for number, minutes in own.items():
        for up in chain(tree, number):
            with_below[up] += minutes
    rows = []
    for number, row in tree.items():
        minutes = with_below[number]
        low, high = row["min"], row["max"]
        if not minutes and low is None and high is None:
            continue
        share = round(100 * minutes / worked, 1) if worked else 0.0
        state = None
        if worked and (low is not None or high is not None):
            state = "below" if low is not None and share < low else \
                    "above" if high is not None and share > high else "within"
        rows.append({"account": number, "name": row["name"], "depth": len(chain(tree, number)) - 1,
                     "minutes": minutes, "own_minutes": own.get(number, 0), "actual": share,
                     "min": low, "max": high, "guardrail": state})
    return rows


def _field_re(cfg: kc.Config) -> re.Pattern:
    return re.compile(rf"^{FIELD}:[ \t]*[\"']?([^\"'\n]*?)[\"']?[ \t]*$", re.M)


def _frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return ""
    end = text.find("\n---", 3)
    return "" if end < 0 else text[4:end + 1]


def own_account(vault: Path, cfg: kc.Config, rel: Path) -> str:
    path = vault / rel
    if not path.is_file():
        return ""
    m = _field_re(cfg).search(_frontmatter(path.read_text(encoding="utf-8", errors="replace")))
    return m.group(1) if m else ""


def account_of(vault: Path, cfg: kc.Config, rel: Path) -> str:
    """The account of the note, or of the nearest hub note above it; may be empty."""
    if number := own_account(vault, cfg, rel):
        return number
    for folder in rel.parents:
        if len(folder.parts) < 2:  # the projects or areas folder itself has no account
            break
        hub = folder / f"{folder.name}.md"
        if hub != rel and (number := own_account(vault, cfg, hub)):
            return number
    return ""


def overview(vault: Path, cfg: kc.Config) -> dict:
    tree, problems = read_tree(vault, cfg)
    linked: dict[str, list[str]] = {}
    unlinked, unknown = [], []
    for rel in map(Path, Targets(vault, cfg).listing()):
        number = account_of(vault, cfg, rel)
        if not number:
            unlinked.append(rel.as_posix())
        elif number not in tree:
            unknown.append({"note": rel.as_posix(), "account": number})
        else:
            linked.setdefault(number, []).append(rel.as_posix())
    rows = [{**row, "depth": len(chain(tree, n)) - 1, "notes": linked.get(n, [])} for n, row in tree.items()]
    return {"accounts": rows, "unlinked": unlinked, "unknown": unknown, "problems": problems}


def assign(vault: Path, cfg: kc.Config, name: str, number: str, write: bool) -> dict:
    tree, problems = read_tree(vault, cfg)
    if number not in tree:
        known = ", ".join(f"{n} {r['name']}".strip() for n, r in tree.items()) or "none yet"
        raise kc.ContractError(f"account {number} is not in the tree. Accounts: {known}")
    try:
        rel = Targets(vault, cfg).resolve(name)
    except ValueError as e:
        raise kc.ContractError(f"{name}: {e}") from None
    text = (vault / rel).read_text(encoding="utf-8")
    if not _frontmatter(text):
        raise kc.ContractError(f"{rel.as_posix()} has no frontmatter; add it first")
    before = own_account(vault, cfg, rel)
    out = {"note": rel.as_posix(), "account": number, "name": tree[number]["name"], "before": before,
           "inherited": "" if before else account_of(vault, cfg, rel),
           "written": write and before != number, "problems": problems}
    if out["written"]:
        head, sep, body = text[4:].partition("\n---")
        lines = head.split("\n")
        stamp = f"{cfg.field_name('updated')}:"
        lines = [f"{stamp} {dt.date.today().isoformat()}" if ln.startswith(stamp) else ln for ln in lines]
        at = next((i for i, ln in enumerate(lines) if ln.startswith(f"{FIELD}:")), None)
        value = f'{FIELD}: "{number}"'
        if at is None:
            lines.append(value)
        else:
            lines[at] = value
        (vault / rel).write_text("---\n" + "\n".join(lines) + sep + body, encoding="utf-8")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    ov = sub.add_parser("overview")
    new = sub.add_parser("assign")
    new.add_argument("--note", required=True)
    new.add_argument("--account", required=True)
    new.add_argument("--write", action="store_true")
    for p in (ov, new):
        p.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if not cfg.enabled(MODULE):
            raise kc.ContractError(f"module '{MODULE}' is not enabled. Run /asb-ledger:setup first.")
        out = overview(vault, cfg) if a.cmd == "overview" else assign(vault, cfg, a.note, a.account, a.write)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
