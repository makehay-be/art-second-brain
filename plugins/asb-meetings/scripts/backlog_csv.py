#!/usr/bin/env python3
"""backlog_csv — reads a CSV export of a backlog (work item query or backlog page).

    backlog_csv.py files [--vault DIR]
        Lists the CSV files in the inbox capture folder.
    backlog_csv.py read FILE [--vault DIR]
        The items as JSON. A column the export lacks is named in
        `missing_columns` and its value is null, so that nothing is guessed.
        Names of people (assignee, creator) are not passed on.

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_contract as kc  # noqa: E402

# Column names per value, in order of preference, compared without case.
COLUMNS = {
    "id": ("id", "work item id"),
    "type": ("work item type", "type"),
    "title": ("title",),
    "state": ("state", "status"),
    "size": ("story points", "effort", "size"),
    "acceptance_criteria": ("acceptance criteria",),
    "iteration": ("iteration path", "iteration"),
    "area": ("area path", "area"),
    "tags": ("tags",),
}
TREE_TITLE = re.compile(r"title (\d+)")


def plain(value: str) -> str:
    """The text of an HTML field."""
    value = re.sub(r"<(br|/p|/div|/li|/h\d)\b[^>]*>", "\n", value, flags=re.I)
    return html.unescape(re.sub(r"<[^>]+>", "", value)).replace("\xa0", " ").strip()


def decode(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def read(path: Path) -> dict:
    if path.suffix.lower() != ".csv":
        raise ValueError(f"{path.name} is not a CSV file; export the backlog as CSV")
    text = decode(path.read_bytes())
    header_line = text.split("\n", 1)[0]
    delimiter = max(",;\t", key=header_line.count)
    csv.field_size_limit(10_000_000)
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter))
    if not rows:
        raise ValueError(f"{path.name} is empty")
    names = [" ".join(h.split()).lower() for h in rows[0]]
    column = {key: next((names.index(n) for n in options if n in names), None)
              for key, options in COLUMNS.items()}
    # A tree query has "Title 1", "Title 2", ...: the filled one gives the level.
    tree = sorted((int(m.group(1)), i) for i, n in enumerate(names) if (m := TREE_TITLE.fullmatch(n)))
    if column["title"] is None and not tree:
        raise ValueError(f"{path.name} has no Title column; found: {', '.join(rows[0])}")

    items: list[dict] = []
    parents: dict[int, str | None] = {}
    for row in rows[1:]:
        if not any(cell.strip() for cell in row):
            continue

        def cell(i: int | None) -> str:
            return row[i].strip() if i is not None and i < len(row) else ""

        item: dict = {key: (cell(i) if i is not None else None) for key, i in column.items()}
        if tree:
            level, item["title"] = next(((n, cell(i)) for n, i in tree if cell(i)), (1, ""))
            item["level"] = level
            item["parent"] = parents.get(level - 1)
            parents[level] = item["id"] or item["title"]
        if item["acceptance_criteria"] is not None:
            item["acceptance_criteria"] = bool(plain(item["acceptance_criteria"]))
        items.append(item)
    missing = [key for key, i in column.items() if i is None and not (key == "title" and tree)]
    return {"file": path.name, "items": items, "missing_columns": missing}


def capture_files(vault: Path, cfg: kc.Config) -> list[str]:
    capture = vault / cfg.folders["inbox"] / "capture"
    found = sorted((p for p in capture.rglob("*.csv") if p.is_file()),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    return [p.relative_to(vault).as_posix() for p in found]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("files", "read"):
        p = sub.add_parser(name)
        p.add_argument("--vault")
        if name == "read":
            p.add_argument("file")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if a.cmd == "files":
            out: object = capture_files(vault, cfg)
        else:
            path = Path(a.file).expanduser()
            out = read(path if path.is_absolute() else vault / path)
        print(json.dumps(out, indent=2))
        return 0
    except (kc.ContractError, ValueError, OSError, csv.Error) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
