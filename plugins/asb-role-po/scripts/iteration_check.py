#!/usr/bin/env python3
"""iteration_check — the state of one iteration (sprint). Reads only.

    iteration_check.py (--file EXPORT.csv | --items -) [--vault DIR] [--date D]
                       [--iteration NAME] [--start D --end D]

--items - reads a JSON list from standard input, for pasted or connector items.
Per item: id, type, title, state, size, acceptance_criteria (true or false),
iteration, tags. A field that the source has and that is empty is "", a field
that the source does not give is left out: it is reported as unknown.

With the pi-cadence module on, the dates of the iteration come from the PI note;
--start and --end are then the dates the backlog tool has, shown when they differ.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backlog_csv  # noqa: E402
import kit_contract as kc  # noqa: E402
import pi_calendar  # noqa: E402

SNAPSHOTS = ("Product-Owner", "Backlog-management")
# A snapshot made at planning, just before the first day, still counts.
PLANNING_DAYS = 3


def name_of(path: str) -> str:
    """The last part of an iteration path."""
    return re.split(r"[\\/]", path.strip())[-1]


def number(value: str) -> float | None:
    try:
        return float(value.replace(",", "."))
    except ValueError:
        return None


def select(items: list[dict], wanted: str | None) -> tuple[list[dict] | None, str | None, list[str]]:
    """The items of the iteration, its name, and the iterations the data holds.

    No items (None) means that the user has to say which iteration."""
    found = sorted({name_of(i["iteration"]) for i in items if i.get("iteration")})
    if not found:
        return items, wanted, found
    if wanted is None:
        if len(found) > 1:
            return None, None, found
        wanted = found[0]
    chosen = [i for i in items if name_of(i.get("iteration") or "").lower() == wanted.lower()]
    if not chosen:
        raise ValueError(f"no items in iteration '{wanted}'; the data has: {', '.join(found)}")
    return chosen, name_of(chosen[0]["iteration"]), found


def short(item: dict) -> dict:
    return {k: item.get(k) for k in ("id", "title", "state")}


def is_blocked(item: dict) -> bool:
    tags = re.split(r"[;,]", str(item.get("tags") or ""))
    return any("blocked" in t.lower() for t in [*tags, str(item.get("state") or "")])


def count(items: list[dict]) -> dict:
    """Tasks have no size and no acceptance criteria of their own, so they are only counted."""
    work = [i for i in items if str(i.get("type") or "").lower() != "task"]
    states: dict[str, dict] = {}
    for item in work:
        row = states.setdefault(item.get("state") or "unknown", {"items": 0, "size": 0.0})
        row["items"] += 1
        row["size"] += number(str(item.get("size") or "")) or 0
    sized = [i for i in work if i.get("size") is not None]
    with_criteria = [i for i in work if i.get("acceptance_criteria") not in (None, "")]
    unknown = []
    if len(sized) < len(work):
        unknown.append("size")
    if len(with_criteria) < len(work):
        unknown.append("acceptance criteria")
    if any(i.get("tags") is None for i in items) and not any(map(is_blocked, items)):
        unknown.append("blocked")
    return {
        "items": len(work), "tasks": len(items) - len(work), "states": states,
        "size": sum(r["size"] for r in states.values()),
        "without_size": [short(i) for i in sized if not str(i["size"]).strip()],
        "size_not_a_number": [short(i) for i in sized
                              if str(i["size"]).strip() and number(str(i["size"])) is None],
        "without_criteria": [short(i) for i in with_criteria if not i["acceptance_criteria"]],
        "blocked": [short(i) for i in items if is_blocked(i)],
        "unknown": unknown,
    }


def snapshot_items(text: str) -> list[tuple[str, str]]:
    """(id, title) of each row of the table under Items."""
    section = re.search(r"^## Items[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            for line in (section.group(1) if section else "").splitlines() if line.strip().startswith("|")]
    if len(rows) < 2:
        return []
    head = [c.lower() for c in rows[0]]
    if "#" not in head or "item" not in head:
        return []
    cells = [(r[head.index("#")], r[head.index("item")]) for r in rows[2:] if len(r) == len(head)]
    return [(key.lstrip("#"), title) for key, title in cells if key or title]


def last_snapshot(vault: Path, cfg: kc.Config, name: str, start: dt.date | None, day: dt.date) -> dict | None:
    """The newest backlog snapshot whose scope names this iteration."""
    folder = vault.joinpath(cfg.folders["areas"], *SNAPSHOTS)
    word = re.compile(rf"(?<![\w.-]){re.escape(name)}(?![\w.-])", re.I)
    found = []
    for path in sorted(folder.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        front = text.split("\n---", 1)[0]
        taken = re.search(r"^snapshot:\s*[\"']?(\d{4}-\d\d-\d\d)", front, re.M)
        scope = re.search(r"^scope:[ \t]*(.*)$", front, re.M)
        if not (taken and scope and word.search(scope.group(1))):
            continue
        date = dt.date.fromisoformat(taken.group(1))
        if date > day or (start and date < start - dt.timedelta(days=PLANNING_DAYS)):
            continue
        found.append((date, path.relative_to(vault).as_posix(), text))
    if not found:
        return None
    date, path, text = max(found)
    return {"path": path, "date": date.isoformat(), "items": snapshot_items(text)}


def compare(items: list[dict], old: list[tuple[str, str]]) -> dict:
    """Added and removed by id, or by title for an item without one."""
    def key(number_: str, title: str) -> str:
        return str(number_).strip() or title.strip().lower()
    before = {key(*row): {"id": row[0], "title": row[1]} for row in old}
    now = {key(str(i.get("id") or ""), str(i.get("title") or "")): short(i)
           for i in items if str(i.get("type") or "").lower() != "task"}
    return {"added": [v for k, v in now.items() if k not in before],
            "removed": [v for k, v in before.items() if k not in now]}


def dates(vault: Path, cfg: kc.Config, day: dt.date, start: dt.date | None, end: dt.date | None) -> dict:
    given = None
    if start and end:
        if end < start:
            raise ValueError("--end is before --start")
        given = {"start": start.isoformat(), "end": end.isoformat()}
    if cfg.enabled(pi_calendar.MODULE):
        status = pi_calendar.status(vault, cfg, day)
        step = status["iteration"]
        if step:
            out = {"source": "PI calendar", "pi": status["pi"]["name"], **step}
            if given and (step["start"], step["end"]) != (given["start"], given["end"]):
                out["backlog_tool_dates"] = given
            return out
    if not given:
        return {"source": None}
    left = pi_calendar._left(day, start, end)
    if day < start or day > end:
        left.update(day=None, days_left=None, weekdays_left=None)
    return {"source": "given", **left}


def check(vault: Path, cfg: kc.Config, items: list[dict], day: dt.date, wanted: str | None,
          start: dt.date | None, end: dt.date | None) -> dict:
    chosen, name, found = select(items, wanted)
    if chosen is None:
        return {"date": day.isoformat(), "choose": found}
    when = dates(vault, cfg, day, start, end)
    first = dt.date.fromisoformat(when["start"]) if when.get("start") else None
    out = {"date": day.isoformat(), "iteration": name, "dates": when,
           "all_items_counted": not found, **count(chosen), "snapshot": None}
    snapshot = last_snapshot(vault, cfg, name, first, day) if name else None
    if snapshot:
        old = snapshot.pop("items")
        out["snapshot"] = {**snapshot, **(compare(chosen, old) if old else {"unreadable": True})}
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--file")
    source.add_argument("--items", choices=["-"])
    ap.add_argument("--vault")
    ap.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--iteration")
    ap.add_argument("--start", type=dt.date.fromisoformat)
    ap.add_argument("--end", type=dt.date.fromisoformat)
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if a.file:
            path = Path(a.file).expanduser()
            items = backlog_csv.read(path if path.is_absolute() else vault / path)["items"]
        else:
            items = json.loads(sys.stdin.read())
            if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
                raise ValueError("--items - expects a JSON list of items")
        print(json.dumps(check(vault, cfg, items, a.date, a.iteration, a.start, a.end), indent=2))
        return 0
    except (kc.ContractError, ValueError, OSError, backlog_csv.csv.Error) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
