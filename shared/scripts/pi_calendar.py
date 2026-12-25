#!/usr/bin/env python3
"""pi_calendar — the calendar of Program Increments (PIs) and their iterations.

    pi_calendar.py status [--date YYYY-MM-DD] [--vault DIR]
        The PI and iteration of that day (default today), and what is left, as JSON.
    pi_calendar.py add --name NAME --start YYYY-MM-DD [--iterations N] [--weeks N]
                       [--no-ip] [--write] [--vault DIR]
        The iterations of a new PI and the hub note they go in, as JSON.
        Only --write writes the note.
    pi_calendar.py folder --name NAME [--vault DIR]
        The folder of that PI, existing or not.

A PI is a note named like its folder, under the areas or archive folder, with a
table of dated iterations under `## Iterations`. That table is the only source
of the dates.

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

MODULE = "pi-cadence"
AREA = "PI"  # folder under the areas folder for new PIs
HEADING_RE = re.compile(r"^(#{1,6}) +(.*?)\s*$")
BAD_NAME = re.compile(r'[\\/:*?"<>|#^\[\]]')


def _iterations_section(lines: list[str]) -> tuple[int | None, list[tuple[int, list[str]]]]:
    """(index of the `## Iterations` heading, table rows below it as (index, cells))."""
    fenced, at, rows = False, None, []
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if fenced:
            continue
        if m := HEADING_RE.match(line):
            if at is not None and len(m.group(1)) <= 2:
                break
            if len(m.group(1)) == 2 and m.group(2).lower() == "iterations":
                at = i
        elif at is not None and line.lstrip().startswith("|"):
            rows.append((i, [c.strip() for c in line.strip().strip("|").split("|")]))
    return at, rows


def _is_rule(cells: list[str]) -> bool:
    return all(c and set(c) <= set("-: ") for c in cells)


def _data_rows(rows: list[tuple[int, list[str]]]) -> list[tuple[int, list[str]]]:
    """The rows below the separator line that hold anything."""
    for n, (_, cells) in enumerate(rows):
        if _is_rule(cells):
            return [r for r in rows[n + 1:] if any(r[1])]
    return []


def read_iterations(text: str) -> list[dict]:
    """Raises ValueError, naming the line, when the table has an error."""
    out: list[dict] = []
    for i, cells in _data_rows(_iterations_section(text.split("\n"))[1]):
        where = f"line {i + 1}"
        if len(cells) < 3 or not cells[0]:
            raise ValueError(f"{where}: needs an iteration, a start and an end")
        try:
            start, end = (dt.date.fromisoformat(c) for c in cells[1:3])
        except ValueError:
            raise ValueError(f"{where}: start and end must be dates as YYYY-MM-DD") from None
        if end < start:
            raise ValueError(f"{where}: the end is before the start")
        if out and start <= out[-1]["end"]:
            raise ValueError(f"{where}: starts before the iteration above it ends")
        if any(cells[0].lower() == row["label"].lower() for row in out):
            raise ValueError(f"{where}: '{cells[0]}' is listed twice")
        out.append({"label": cells[0], "start": start, "end": end})
    return out


def load(vault: Path, cfg: kc.Config) -> tuple[list[dict], list[str]]:
    """Every PI with a calendar, by start date, and the tables that cannot be read."""
    pis, problems = [], []
    for key in ("areas", "archive"):
        for path in sorted((vault / cfg.folders[key]).rglob("*.md")):
            if path.stem != path.parent.name:
                continue
            rel = path.relative_to(vault).as_posix()
            try:
                rows = read_iterations(path.read_text(encoding="utf-8", errors="replace"))
            except ValueError as e:
                problems.append(f"{rel}, {e}")
                continue
            if rows:
                pis.append({"name": path.stem, "path": rel, "start": rows[0]["start"],
                            "end": rows[-1]["end"], "iterations": rows})
    pis.sort(key=lambda p: (p["start"], p["name"]))
    for a, b in zip(pis, pis[1:]):
        if b["start"] <= a["end"]:
            problems.append(f"{a['name']} and {b['name']} overlap")
    return pis, problems


def without_calendar(vault: Path, cfg: kc.Config, pis: list[dict]) -> list[str]:
    """PIs the vault already knows from their folder or objectives, but that have no iterations."""
    have = {p["name"] for p in pis}
    new_ones = vault / cfg.folders["areas"] / AREA
    found = set()
    for key in ("areas", "archive"):
        for folder in (vault / cfg.folders[key]).rglob("*"):
            if folder.is_dir() and folder.name not in have and (
                    folder.parent == new_ones or any(folder.glob(f"PIO-{folder.name}-*.md"))):
                found.add(folder.name)
    return sorted(found)


def pi_folder(vault: Path, cfg: kc.Config, name: str) -> Path:
    """The folder of a PI, relative to the vault: the existing one, or a new one under <areas>/PI."""
    if not name or name != name.strip() or name.startswith(".") or BAD_NAME.search(name) or name == AREA:
        raise kc.ContractError(f"'{name}' cannot be the name of a PI")
    for key in ("areas", "archive"):
        hits = sorted(p.relative_to(vault) for p in (vault / cfg.folders[key]).rglob("*")
                      if p.is_dir() and p.name == name)
        if len(hits) > 1:
            raise kc.ContractError(f"more than one folder named {name}: " + ", ".join(h.as_posix() for h in hits))
        if hits:
            return hits[0]
    return Path(cfg.folders["areas"]) / AREA / name


def propose(start: dt.date, count: int, weeks: int, ip: bool) -> list[dict]:
    if not (1 <= count <= 12 and 1 <= weeks <= 6):
        raise kc.ContractError("a PI takes 1 to 12 iterations of 1 to 6 weeks")
    out = []
    for n in range(count):
        first = start + dt.timedelta(weeks=weeks * n)
        label = "IP" if ip and count > 1 and n == count - 1 else str(n + 1)
        out.append({"label": label, "start": first, "end": first + dt.timedelta(weeks=weeks, days=-1)})
    return out


def _new_note(vault: Path, cfg: kc.Config, name: str) -> str:
    template = vault / cfg.folders["meta"] / "Templates" / "_tmpl-pi.md"
    if not template.is_file():
        raise kc.ContractError(f"template {template} is missing; run /asb-pi-cadence:setup")
    text = template.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    return text.replace("{{title}}", name).replace("{{date:YYYY-MM-DD}}", today).replace("{{date}}", today)


def _with_table(text: str, cfg: kc.Config, rows: list[dict]) -> str:
    """The note with the rows in its iterations table; the table is added when missing."""
    lines = text.split("\n")
    body = [f"| {r['label']} | {r['start']} | {r['end']} |" for r in rows]
    head = ["| Iteration | Start | End |", "|---|---|---|"]
    at, table = _iterations_section(lines)
    if at is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ["", "## Iterations", "", *head, *body, ""]
    else:
        rule = next((i for i, cells in table if _is_rule(cells)), None)
        if rule is None:
            lines[at + 1:at + 1] = ["", *head, *body]
        else:
            # empty rows below the separator give way to the new ones
            end = rule + 1
            while end < len(lines) and lines[end].lstrip().startswith("|"):
                end += 1
            lines[rule + 1:end] = body
    updated = f"{cfg.field_name('updated')}:"
    if lines[0] == "---":
        for i in range(1, len(lines)):
            if lines[i] == "---":
                break
            if lines[i].startswith(updated):
                lines[i] = f"{updated} {dt.date.today().isoformat()}"
    return "\n".join(lines)


def _hub(vault: Path, cfg: kc.Config) -> Path:
    return vault / cfg.folders["areas"] / AREA / f"{AREA}.md"


def _unlisted(vault: Path, cfg: kc.Config, names: list[str]) -> list[str]:
    """The PIs without a link in the PI area note."""
    hub = _hub(vault, cfg)
    if not hub.is_file():
        return []
    text = hub.read_text(encoding="utf-8")
    return [n for n in names if not re.search(rf"\[\[{re.escape(n)}(\\?\||\]\])", text)]


def _list_in_hub(vault: Path, cfg: kc.Config, names: list[str]) -> None:
    """Adds a link per PI under `## Program Increments` of the PI area note."""
    if not names:
        return
    lines = _hub(vault, cfg).read_text(encoding="utf-8").split("\n")
    new = [f"- [[{n}]]" for n in names]
    at = next((i for i, line in enumerate(lines) if line.strip().lower() == "## program increments"), None)
    if at is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ["", "## Program Increments", "", *new, ""]
    else:
        end = next((i for i in range(at + 1, len(lines)) if HEADING_RE.match(lines[i])), len(lines))
        last = max((i for i in range(at, end) if lines[i].strip()), default=at)
        lines[last + 1:last + 1] = new if last > at else ["", *new]
    _hub(vault, cfg).write_text("\n".join(lines), encoding="utf-8")


def _public(rows: list[dict]) -> list[dict]:
    return [{**r, "start": r["start"].isoformat(), "end": r["end"].isoformat()} for r in rows]


def add(vault: Path, cfg: kc.Config, name: str, start: dt.date, count: int, weeks: int,
        ip: bool, write: bool) -> dict:
    rel = pi_folder(vault, cfg, name) / f"{name}.md"
    elsewhere = [p.relative_to(vault).as_posix() for p in vault.rglob(f"{name}.md")
                 if p.relative_to(vault) != rel and not any(x.startswith(".") for x in p.relative_to(vault).parts)]
    if elsewhere:
        raise kc.ContractError(f"a note named {name} already exists: {', '.join(sorted(elsewhere))}")
    note = vault / rel
    text = note.read_text(encoding="utf-8") if note.is_file() else None
    pis, problems = load(vault, cfg)
    try:
        current = read_iterations(text) if text is not None else []
    except ValueError as e:
        raise kc.ContractError(f"{rel.as_posix()}, {e}") from None
    if current:
        return {"pi": name, "path": rel.as_posix(), "note": "exists", "written": False,
                "iterations": _public(current), "overlaps": [], "problems": problems}
    rows = propose(start, count, weeks, ip)
    first, last = rows[0]["start"], rows[-1]["end"]
    result = {
        "pi": name, "path": rel.as_posix(), "note": "create" if text is None else "extend",
        "written": write, "start": first.isoformat(), "start_day": f"{first:%A}", "end": last.isoformat(),
        "iterations": _public(rows),
        "overlaps": [p["name"] for p in pis if p["name"] != name and p["start"] <= last and first <= p["end"]],
        "without_calendar": [n for n in without_calendar(vault, cfg, pis) if n != name],
        "problems": problems,
    }
    # every PI that the area note does not link yet, oldest first, so that a new PI also repairs the list
    known = sorted([(p["start"], p["name"]) for p in pis if p["name"] != name] + [(first, name)])
    result["hub_links"] = _unlisted(vault, cfg, [n for _, n in known])
    if write:
        new = _with_table(_new_note(vault, cfg, name) if text is None else text, cfg, rows)
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(new, encoding="utf-8")
        _list_in_hub(vault, cfg, result["hub_links"])
    return result


def weekdays(first: dt.date, last: dt.date) -> int:
    """Monday to Friday, both ends included."""
    return sum((first + dt.timedelta(days=n)).weekday() < 5 for n in range((last - first).days + 1))


def _left(day: dt.date, start: dt.date, end: dt.date) -> dict:
    return {"start": start.isoformat(), "end": end.isoformat(), "day": (day - start).days + 1,
            "days": (end - start).days + 1, "days_left": (end - day).days,
            "weekdays_left": weekdays(day + dt.timedelta(days=1), end)}


def _around(day: dt.date, rows: list[dict], key: str) -> tuple[dict | None, dict | None]:
    """The last one that ended before this day and the first one that starts after it."""
    def short(row: dict | None) -> dict | None:
        return row and {key: row[key], "start": row["start"].isoformat(), "end": row["end"].isoformat()}
    before = [r for r in rows if r["end"] < day]
    after = [r for r in rows if r["start"] > day]
    return (short(max(before, key=lambda r: r["end"], default=None)),
            short(min(after, key=lambda r: r["start"], default=None)))


def current_pi(pis: list[dict], day: dt.date) -> dict | None:
    hits = [p for p in pis if p["start"] <= day <= p["end"]]
    return hits[-1] if hits else None


def status(vault: Path, cfg: kc.Config, day: dt.date) -> dict:
    pis, problems = load(vault, cfg)
    out = {"date": day.isoformat(), "known": [p["name"] for p in pis],
           "without_calendar": without_calendar(vault, cfg, pis), "pi": None, "iteration": None,
           "problems": problems}
    now = current_pi(pis, day)
    if not now:
        out["previous_pi"], out["next_pi"] = _around(day, pis, "name")
        return out
    out["pi"] = {"name": now["name"], "path": now["path"], **_left(day, now["start"], now["end"])}
    step = next((r for r in now["iterations"] if r["start"] <= day <= r["end"]), None)
    if step:
        out["iteration"] = {"label": step["label"], **_left(day, step["start"], step["end"])}
        after = [r for r in now["iterations"] if r["start"] > step["end"]]
        out["next_iteration"] = _around(step["end"], after, "label")[1]
        if not after:
            out["next_pi"] = _around(now["end"], pis, "name")[1]
    else:
        out["previous_iteration"], out["next_iteration"] = _around(day, now["iterations"], "label")
    return out


def period(vault: Path, cfg: kc.Config, name: str, iteration: str | None,
           day: dt.date) -> tuple[dt.date, dt.date, dict]:
    """First and last day of a PI ('current' or a name), or of one of its iterations."""
    if not cfg.enabled(MODULE):
        raise kc.ContractError(f"module '{MODULE}' is not enabled. Run /asb-pi-cadence:setup first.")
    pis, problems = load(vault, cfg)
    known = ", ".join(p["name"] for p in pis) or "none"
    if name == "current":
        pi = current_pi(pis, day)
        if not pi:
            raise kc.ContractError(f"no PI covers {day}. Known: {known}. " + "; ".join(problems))
    else:
        pi = next((p for p in pis if p["name"].lower() == name.lower()), None)
        if not pi:
            raise kc.ContractError(f"no calendar for a PI named {name}. Known: {known}. " + "; ".join(problems))
    label = {"pi": pi["name"]}
    if iteration is None:
        return pi["start"], pi["end"], label
    if iteration.lower() == "current":
        step = next((r for r in pi["iterations"] if r["start"] <= day <= r["end"]), None)
    else:
        step = next((r for r in pi["iterations"] if r["label"].lower() == iteration.lower()), None)
    if not step:
        labels = ", ".join(r["label"] for r in pi["iterations"])
        raise kc.ContractError(f"{pi['name']} has no iteration '{iteration}' on {day}. Iterations: {labels}")
    return step["start"], step["end"], {**label, "iteration": step["label"]}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("status")
    st.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    new = sub.add_parser("add")
    new.add_argument("--name", required=True)
    new.add_argument("--start", required=True, type=dt.date.fromisoformat)
    new.add_argument("--iterations", type=int, default=5)
    new.add_argument("--weeks", type=int, default=2)
    new.add_argument("--no-ip", action="store_true")
    new.add_argument("--write", action="store_true")
    where = sub.add_parser("folder")
    where.add_argument("--name", required=True)
    for p in (st, new, where):
        p.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if not cfg.enabled(MODULE):
            raise kc.ContractError(f"module '{MODULE}' is not enabled. Run /asb-pi-cadence:setup first.")
        if a.cmd == "status":
            print(json.dumps(status(vault, cfg, a.date), indent=2))
        elif a.cmd == "add":
            out = add(vault, cfg, a.name, a.start, a.iterations, a.weeks, not a.no_ip, a.write)
            print(json.dumps(out, indent=2))
        else:
            print(pi_folder(vault, cfg, a.name).as_posix())
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
