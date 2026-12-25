#!/usr/bin/env python3
"""bookings — the deterministic parts of the time skills.

    bookings.py targets [--vault DIR]
        Lists the projects and areas that time can be booked on, as JSON.
    bookings.py check [--date YYYY-MM-DD] [--vault DIR] < LINES
        Reads proposed booking lines from standard input and checks them
        together with the bookings already in that daily note. Writes nothing.
    bookings.py meetings [--date YYYY-MM-DD] [--vault DIR]
        Lists the meetings in that daily note as JSON: the link to use in a
        booking, whether one exists, and bookings that may lack the link.
    bookings.py report [PERIOD] [--vault DIR]
        Totals, shares against the time plan, and problems, as JSON.
    bookings.py export [PERIOD] [--vault DIR]
        One row per booking, separated by semicolons. The number of lines left
        out goes to standard error.
    bookings.py draw [--date YYYY-MM-DD] [--week] [--write | --refresh] [--vault DIR]
        The picture of a day (timeline) or, with --week, of its ISO week
        (treemap): its path, its line for the note, and whether they exist, as
        JSON. Only --write draws it. --refresh draws it only when it exists.
PERIOD is [--date YYYY-MM-DD] for one day (default today), --week for the ISO
week of that date, or --from YYYY-MM-DD --to YYYY-MM-DD. With the pi-cadence
module, report and export also take --pi [NAME] (default the PI of the date) and
--iteration LABEL|current, alone or with --pi.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import journal as jn  # noqa: E402
import kit_contract as kc  # noqa: E402
import ledger as lg  # noqa: E402
import pi_calendar as pc  # noqa: E402
import time_views as tv  # noqa: E402
from targets import Targets, link_name  # noqa: E402

PLAN_NOTE = "Time-plan.md"
HEADING = "Time"
MEETINGS_HEADING = "Meetings"
VIEWS_FOLDER = "Time-views"
LINE_RE = re.compile(r"^\s*[-*] +(.*)$")
RANGE_RE = re.compile(r"^(\d{1,2}):(\d{2})\s*[-\u2013]\s*(\d{1,2}):(\d{2})(?=\s|$)")
DURATION_RE = re.compile(r"^(?:(\d+)h(?:(\d{1,2})m?)?|(\d+)m|(\d+[.,]\d+)h)(?=\s|$)")
FIELD_RE = re.compile(r"\[(for|item|about|ledger)::\s*((?:\[\[[^\]]*\]\]|[^\[\]])*)\]")
LINK_RE = re.compile(r"^\[\[([^\]]+)\]\]$")
ANY_LINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
PICTURE_RE = re.compile(r"^\s*(?:[-*] +)?!(?:\[\[[^\]]+\]\]|\[[^\]]*\]\([^)]*\))\s*$")
HEADING_RE = re.compile(r"^(#{1,6}) +(.*?)\s*$")
MEETING_RE = re.compile(r"^(\d{1,2}):(\d{2})(?:\s*[-\u2013]\s*(\d{1,2}):(\d{2}))?\s+(.+)$")


@dataclass
class Booking:
    date: dt.date
    line: int
    text: str
    start: int | None
    end: int | None
    minutes: int
    target: str
    item: str
    description: str
    about: str = ""
    account: str = ""  # the account written on the line, with the ledger module


def clock(minutes: int | None) -> str:
    return "" if minutes is None else f"{minutes // 60:02d}:{minutes % 60:02d}"


def link_label(inner: str) -> str:
    alias = re.split(r"\\?\|", inner, maxsplit=1)
    return (alias[1] if len(alias) > 1 else link_name(inner).rsplit("/", 1)[-1]).strip()


def parse_line(day: dt.date, number: int, text: str) -> Booking:
    """Raises ValueError with the reason when the line is not a booking."""
    m = LINE_RE.match(text)
    if not m:
        raise ValueError("not a list line")
    rest = m.group(1).strip()
    start = end = None
    if m := RANGE_RE.match(rest):
        h1, m1, h2, m2 = map(int, m.groups())
        start, end = h1 * 60 + m1, h2 * 60 + m2
        if m1 > 59 or m2 > 59 or end > 24 * 60:
            raise ValueError("not a valid time")
        if end <= start:
            raise ValueError("the end is not after the start")
        minutes = end - start
    elif m := DURATION_RE.match(rest):
        hours, extra, only, decimal = m.groups()
        if decimal:
            minutes = round(float(decimal.replace(",", ".")) * 60)
        else:
            minutes = int(only) if only else int(hours) * 60 + int(extra or 0)
        if int(extra or 0) > 59:
            raise ValueError("not a valid duration")
        if not 0 < minutes <= 24 * 60:
            raise ValueError("the duration must be more than zero and at most 24 hours")
    else:
        raise ValueError("no time range or duration at the start")
    rest = rest[m.end():]
    found: dict[str, list[str]] = {"for": [], "item": [], "about": [], "ledger": []}
    for key, value in FIELD_RE.findall(rest):
        found[key].append(value.strip())
    if len(found["for"]) != 1:
        raise ValueError("needs exactly one [for:: [[project or area]]]")
    link = LINK_RE.match(found["for"][0])
    if not link or not link_name(link.group(1)):
        raise ValueError("'for' must be one link: [for:: [[project or area]]]")
    if len(found["item"]) > 1:
        raise ValueError("more than one item")
    about = LINK_RE.match(found["about"][0]) if len(found["about"]) == 1 else None
    if found["about"] and not about:
        raise ValueError("'about' must be one link: [about:: [[note]]]")
    if len(found["ledger"]) > 1:
        raise ValueError("more than one ledger account")
    description = " ".join(FIELD_RE.sub(" ", rest).split())
    if not description:
        raise ValueError("no description")
    return Booking(day, number, text.strip(), start, end, minutes, link_name(link.group(1)),
                   "".join(found["item"]), description, about.group(1) if about else "",
                   "".join(found["ledger"]))


def plain_lines(text: str):
    """(number, line) of every line outside code blocks."""
    fenced = False
    for n, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            yield n, line


def headings(text: str) -> list[tuple[int, str]]:
    """(level, text) of every heading."""
    return [(len(m.group(1)), m.group(2)) for _, line in plain_lines(text) if (m := HEADING_RE.match(line))]


def fold(heading: str) -> str:
    """Obsidian ignores case, spacing and most punctuation when it follows a heading link."""
    return " ".join(re.sub(r"[!-&(-,./:-@\[-^`{-~\s]+", " ", heading).lower().split())


def heading_link(heading: str) -> str:
    """The heading as Obsidian accepts it inside a link."""
    return " ".join(re.sub(r"[\[\]|#^:%\\]+", " ", heading).split())


def time_lines(text: str) -> list[tuple[int, str]]:
    """The lines under the time heading, without empty ones, code blocks and pictures."""
    rows, inside = [], False
    for n, line in plain_lines(text):
        if m := HEADING_RE.match(line):
            if len(m.group(1)) <= 2:
                inside = len(m.group(1)) == 2 and m.group(2).lower() == HEADING.lower()
            continue
        if inside and line.strip() not in ("", "-", "*") and not PICTURE_RE.match(line):
            rows.append((n, line))
    return rows


def parse_lines(day: dt.date, lines: list[tuple[int, str]]) -> tuple[list[Booking], list[dict]]:
    good, bad = [], []
    for n, line in lines:
        try:
            good.append(parse_line(day, n, line))
        except ValueError as e:
            bad.append({"date": day.isoformat(), "line": n, "text": line.strip(), "reason": str(e)})
    return good, bad


def covers(plan: Path, target: Path) -> bool:
    """A hub note covers its folder; any other note covers only itself."""
    return plan == target or (plan.stem == plan.parent.name and plan.parent in target.parents)


def read_plan(vault: Path, cfg: kc.Config, targets: Targets) -> tuple[list[dict], list[str]]:
    note = vault / cfg.folders["meta"] / PLAN_NOTE
    if not note.is_file():
        raise kc.ContractError(f"{note} is missing; run /asb-time:setup")
    rows, problems, fenced = [], [], False
    for line in note.read_text(encoding="utf-8").split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if fenced or not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.replace("\\|", "\0").strip().strip("|").split("|")]
        link = LINK_RE.match(cells[0].replace("\0", "|"))
        if not link:
            if "[[" in cells[0]:
                problems.append(f"{line.strip()}: the first column must be one link")
            continue
        name, share = link_name(link.group(1)), cells[1] if len(cells) > 1 else ""
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*%?", share)
        if share.lower() != "not worked" and not m:
            problems.append(f"{name}: '{share}' is not a percentage or 'not worked'")
            continue
        try:
            path = targets.resolve(name)
        except ValueError as e:
            problems.append(f"{name}: {e}")
            continue
        if any(r["path"] == path for r in rows):
            problems.append(f"{name}: listed twice, only the first line counts")
            continue
        rows.append({"target": path.stem, "path": path,
                     "share": float(m.group(1).replace(",", ".")) if m else None})
    total = sum(r["share"] or 0 for r in rows)
    if any(r["share"] is not None for r in rows) and abs(total - 100) > 0.05:
        problems.append(f"the shares add up to {total:g}%, not 100%")
    return rows, problems


def load_period(vault: Path, cfg: kc.Config, first: dt.date, last: dt.date) -> tuple[list[Booking], list[dict]]:
    good, bad = [], []
    for day, path in jn.journal_notes(vault, cfg):
        if first <= day <= last and jn.DAY_RE.match(path.stem):
            g, b = parse_lines(day, time_lines(path.read_text(encoding="utf-8")))
            good += g
            bad += b
    good.sort(key=lambda b: (b.date, b.start is None, b.start or 0, b.line))
    return good, bad


def daily_text(vault: Path, cfg: kc.Config, day: dt.date) -> str:
    return "\n".join(path.read_text(encoding="utf-8") for d, path in jn.journal_notes(vault, cfg)
                     if d == day and jn.DAY_RE.match(path.stem))


def split_about(about: str) -> tuple[str, str]:
    """(note, heading) of a link; both may be empty."""
    note, _, anchor = re.split(r"\\?\|", about, maxsplit=1)[0].partition("#")
    return note.strip().removesuffix(".md"), anchor.rsplit("#", 1)[-1].strip()


class Links:
    """Checks whether the note and heading of an `about` link exist."""

    def __init__(self, vault: Path, cfg: kc.Config):
        self.vault, self.cfg = vault, cfg
        self.files: dict[str, list[Path]] | None = None

    def find(self, note: str) -> list[Path]:
        if self.files is None:
            self.files = {}
            for path in sorted(self.vault.rglob("*")):
                rel = path.relative_to(self.vault)
                if path.is_file() and not any(part.startswith(".") for part in rel.parts):
                    self.files.setdefault((rel.stem if rel.suffix == ".md" else rel.name).lower(), []).append(rel)
        wanted = note.lower()
        return [p for p in self.files.get(wanted.rsplit("/", 1)[-1], [])
                if "/" not in wanted
                or f"/{(p.with_suffix('') if p.suffix == '.md' else p).as_posix()}".lower().endswith(f"/{wanted}")]

    def problem(self, b: Booking) -> str:
        note, anchor = split_about(b.about)
        if note:
            hits = self.find(note)
            if not hits:
                return "no note with this name"
            texts = [(self.vault / p).read_text(encoding="utf-8", errors="replace") for p in hits if p.suffix == ".md"]
        else:
            texts = [daily_text(self.vault, self.cfg, b.date)]
        if anchor.startswith("^"):
            found = any(re.search(rf"(?:^|\s){re.escape(anchor)}\s*$", t, re.M) for t in texts)
        else:
            found = not anchor or any(fold(h) == fold(anchor) for t in texts for _, h in headings(t))
        return "" if found else "no such heading in that note"


def meetings(vault: Path, cfg: kc.Config, day: dt.date, bookings: list[Booking]) -> list[dict]:
    """The level 3 headings under the meetings heading of one daily note."""
    if not cfg.enabled("meetings"):
        return []
    found = headings(daily_text(vault, cfg, day))
    folded = [fold(h) for _, h in found]
    rows, inside = [], False
    for level, text in found:
        if level <= 2:
            inside = level == 2 and text.lower() == MEETINGS_HEADING.lower()
        if not inside or level != 3:
            continue
        start = end = None
        title = text
        if (m := MEETING_RE.match(text)) and int(m.group(1)) < 24 and int(m.group(2)) < 60:
            title = m.group(5)
            start = int(m.group(1)) * 60 + int(m.group(2))
            if m.group(3) and int(m.group(4)) < 60 and start < (e := int(m.group(3)) * 60 + int(m.group(4))) <= 24 * 60:
                end = e
        booked = []
        for b in bookings:
            note, anchor = split_about(b.about)
            if anchor and note.rsplit("/", 1)[-1] in ("", day.isoformat()) and fold(anchor) == fold(text):
                booked.append(b.text)
        rows.append({
            "heading": text, "title": title, "start": clock(start), "end": clock(end),
            "link": f"[[#{heading_link(text)}|meeting]]", "ambiguous": folded.count(fold(text)) > 1,
            "booked": booked,
            "maybe_booked": [b.text for b in bookings if not booked and not b.about and start is not None
                             and b.start is not None and b.start <= start < b.end],
        })
    return rows


class Accounts:
    """The account of each booking: the one on its line, or that of its project or area."""

    def __init__(self, vault: Path, cfg: kc.Config, targets: Targets):
        self.vault, self.cfg, self.targets = vault, cfg, targets
        self.tree, self.problems = lg.read_tree(vault, cfg)

    def of(self, b: Booking) -> str:
        if b.account:
            return b.account
        try:
            return lg.account_of(self.vault, self.cfg, self.targets.resolve(b.target))
        except ValueError:
            return ""

    def table(self, bookings: list[Booking], free: set[int], worked: int) -> dict:
        """Time per account, the accounts below it included, and what has no account."""
        own: dict[str, int] = {}
        none: dict[str, int] = {}
        for i, b in enumerate(bookings):
            if i in free:
                continue
            if number := self.of(b):
                own[number] = own.get(number, 0) + b.minutes
            else:
                none[b.target] = none.get(b.target, 0) + b.minutes
        return {"accounts": lg.totals(self.tree, own, worked),
                "no_account": [{"target": t, "minutes": m} for t, m in sorted(none.items())]}

    def unknown(self, bookings: list[Booking]) -> list[dict]:
        return [{"date": b.date.isoformat(), "text": b.text, "account": number}
                for b in bookings if (number := self.of(b)) and number not in self.tree]


def find_problems(bookings: list[Booking], targets: Targets, links: Links) -> dict:
    overlaps, gaps, unknown, broken = [], [], [], []
    for b in bookings:
        if b.about and (reason := links.problem(b)):
            broken.append({"date": b.date.isoformat(), "text": b.text, "link": b.about, "reason": reason})
        try:
            targets.resolve(b.target)
        except ValueError as e:
            unknown.append({"date": b.date.isoformat(), "text": b.text, "target": b.target, "reason": str(e)})
    for day in sorted({b.date for b in bookings}):
        ranges = [b for b in bookings if b.date == day and b.start is not None]
        latest = None
        for i, b in enumerate(ranges):
            overlaps += [{"date": day.isoformat(), "lines": [b.text, c.text]}
                         for c in ranges[i + 1:] if c.start < b.end]
            if latest is not None and b.start > latest:
                gaps.append({"date": day.isoformat(), "from": clock(latest), "to": clock(b.start)})
            latest = max(latest or 0, b.end)
    return {"overlaps": overlaps, "gaps": gaps, "unknown_targets": unknown, "broken_links": broken}


def report(vault: Path, cfg: kc.Config, first: dt.date, last: dt.date) -> dict:
    bookings, unreadable = load_period(vault, cfg, first, last)
    targets = Targets(vault, cfg)
    plan, plan_problems = read_plan(vault, cfg, targets)
    per_day: dict[str, int] = {}
    per_target: dict[str, int] = {}
    per_plan = [0] * len(plan)
    unplanned: dict[str, int] = {}
    free: set[str] = set()  # targets marked as not worked
    free_lines: set[int] = set()
    for i_line, b in enumerate(bookings):
        per_day[b.date.isoformat()] = per_day.get(b.date.isoformat(), 0) + b.minutes
        try:
            path = targets.resolve(b.target)
        except ValueError:
            path = None
        name = path.stem if path else b.target
        per_target[name] = per_target.get(name, 0) + b.minutes
        fits = [i for i, row in enumerate(plan) if path and covers(row["path"], path)]
        if fits:  # the nearest planned note wins
            best = max(fits, key=lambda i: (plan[i]["path"] == path, len(plan[i]["path"].parts)))
            per_plan[best] += b.minutes
            if plan[best]["share"] is None:
                free.add(name)
                free_lines.add(i_line)
        else:
            unplanned[name] = unplanned.get(name, 0) + b.minutes
    total = sum(per_day.values())
    off = sum(m for m, row in zip(per_plan, plan) if row["share"] is None)
    worked = total - off

    def share(minutes: int) -> float:
        return round(100 * minutes / worked, 1) if worked else 0.0

    def biggest(rows: dict[str, int]) -> list[tuple[str, int]]:
        return sorted(rows.items(), key=lambda kv: (-kv[1], kv[0]))

    out = {
        "from": first.isoformat(), "to": last.isoformat(),
        "minutes": total, "worked_minutes": worked,
        "days": [{"date": d, "minutes": m} for d, m in sorted(per_day.items())],
        "targets": [{"target": t, "minutes": m, "actual": None if t in free else share(m)}
                    for t, m in biggest(per_target)],
        "plan": [{"target": r["target"], "planned": r["share"], "actual": share(m),
                  "difference": round(share(m) - r["share"], 1), "minutes": m}
                 for r, m in zip(plan, per_plan) if r["share"] is not None],
        "unplanned": [{"target": t, "actual": share(m), "minutes": m} for t, m in biggest(unplanned)],
        "not_worked": [{"target": r["target"], "minutes": m} for r, m in zip(plan, per_plan)
                       if r["share"] is None and m],
        "problems": {"unreadable": unreadable, **find_problems(bookings, targets, Links(vault, cfg)),
                     "plan": plan_problems},
    }
    if cfg.enabled(lg.MODULE):
        accounts = Accounts(vault, cfg, targets)
        out.update(accounts.table(bookings, free_lines, worked))
        out["problems"]["unknown_accounts"] = accounts.unknown(bookings)
        out["problems"]["ledger"] = accounts.problems
    if first == last and cfg.enabled("meetings"):
        out["meetings_not_booked"] = [m["heading"] for m in meetings(vault, cfg, first, bookings) if not m["booked"]]
    return out


def export(vault: Path, cfg: kc.Config, first: dt.date, last: dt.date) -> tuple[str, int]:
    bookings, unreadable = load_period(vault, cfg, first, last)
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    accounts = Accounts(vault, cfg, Targets(vault, cfg)) if cfg.enabled(lg.MODULE) else None
    w.writerow(["date", "start", "end", "hours", "target", "item", "description"] + (["account"] if accounts else []))
    for b in bookings:
        w.writerow([b.date.isoformat(), clock(b.start), clock(b.end), f"{b.minutes / 60:.2f}",
                    b.target.rsplit("/", 1)[-1], b.item,
                    ANY_LINK_RE.sub(lambda m: link_label(m.group(1)), b.description)]
                   + ([accounts.of(b)] if accounts else []))
    return out.getvalue(), len(unreadable)


def draw(vault: Path, cfg: kc.Config, day: dt.date, week: bool, mode: str) -> dict:
    """mode: '' looks only, 'write' draws, 'refresh' draws when the picture exists."""
    monday = day - dt.timedelta(days=day.weekday())
    first, last = (monday, monday + dt.timedelta(days=6)) if week else (day, day)
    name = jn.week_name(day) if week else day.isoformat()
    picture = vault / cfg.folders["journal"] / VIEWS_FOLDER / f"{name}-time.svg"
    note = next((p for _, p in jn.journal_notes(vault, cfg) if p.stem == name), None)
    shown = note is not None and any(picture.name in line for _, line in plain_lines(note.read_text(encoding="utf-8"))
                                     if PICTURE_RE.match(line))
    numbers = report(vault, cfg, first, last)
    minutes = numbers["worked_minutes" if week else "minutes"]
    exists = picture.is_file()
    drawn = bool(minutes) and (mode == "write" or (mode == "refresh" and exists))
    if drawn:
        targets = Targets(vault, cfg)
        order = [r["target"] for r in read_plan(vault, cfg, targets)[0]]
        order += [n for n in sorted({Path(p).stem for p in targets.listing()}) if n not in order]
        if week:
            svg = tv.treemap(monday, [(t["target"], t["minutes"], t["actual"]) for t in numbers["targets"]
                                      if t["actual"] is not None],
                             [(t["target"], t["minutes"]) for t in numbers["targets"] if t["actual"] is None], order)
        else:
            slots = []
            for b in load_period(vault, cfg, day, day)[0]:
                try:
                    target = targets.resolve(b.target).stem
                except ValueError:
                    target = b.target
                text = ANY_LINK_RE.sub(lambda m: link_label(m.group(1)), b.description)
                slots.append(tv.Slot(target, text, b.minutes, b.start, b.end))
            svg = tv.timeline(day, slots, order)
        picture.parent.mkdir(parents=True, exist_ok=True)
        picture.write_text(svg, encoding="utf-8")
    return {
        "picture": picture.relative_to(vault).as_posix(), "embed": f"![[{picture.name}]]",
        "existed": exists, "drawn": drawn, "minutes": minutes,
        "not_worked_minutes": numbers["minutes"] - minutes,
        "note": (note or jn.note_path(vault, cfg, day, week)).relative_to(vault).as_posix(),
        "note_exists": note is not None, "shown_in_note": shown,
        "left_out": [row["text"] for row in numbers["problems"]["unreadable"]],
    }


def check(vault: Path, cfg: kc.Config, day: dt.date, text: str) -> dict:
    existing, _ = load_period(vault, cfg, day, day)
    new, bad = parse_lines(day, [(n, line) for n, line in enumerate(text.split("\n"), 1) if line.strip()])
    both = sorted(existing + new, key=lambda b: (b.start is None, b.start or 0))
    out = {"date": day.isoformat(), "minutes": sum(b.minutes for b in both),
            "new_minutes": sum(b.minutes for b in new),
            "problems": {"unreadable": bad, **find_problems(both, Targets(vault, cfg), Links(vault, cfg))}}
    if cfg.enabled(lg.MODULE):
        out["problems"]["unknown_accounts"] = Accounts(vault, cfg, Targets(vault, cfg)).unknown(both)
    return out


def period(a: argparse.Namespace) -> tuple[dt.date, dt.date]:
    """The days of the arguments, except a PI or iteration: see pi_calendar."""
    if a.first or a.last:
        if not (a.first and a.last) or a.week or a.date:
            raise kc.ContractError("give --from and --to together, without --date or --week")
        if a.last < a.first:
            raise kc.ContractError("--to is before --from")
        return a.first, a.last
    day = a.date or dt.date.today()
    if not a.week:
        return day, day
    monday = day - dt.timedelta(days=day.weekday())
    return monday, monday + dt.timedelta(days=6)


def days(vault: Path, cfg: kc.Config, a: argparse.Namespace) -> tuple[dt.date, dt.date, dict]:
    """First and last day of a report or export, and the PI and iteration when asked by name."""
    if not (a.pi or a.iteration):
        return (*period(a), {})
    if a.first or a.last or a.week:
        raise kc.ContractError("give --pi or --iteration without --week, --from and --to")
    return pc.period(vault, cfg, a.pi or "current", a.iteration, a.date or dt.date.today())


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("targets", "meetings", "check", "report", "export", "draw"):
        p = sub.add_parser(name)
        p.add_argument("--vault")
        if name != "targets":
            p.add_argument("--date", type=dt.date.fromisoformat)
        if name in ("report", "export", "draw"):
            p.add_argument("--week", action="store_true")
        if name == "draw":
            how = p.add_mutually_exclusive_group()
            how.add_argument("--write", dest="mode", action="store_const", const="write", default="")
            how.add_argument("--refresh", dest="mode", action="store_const", const="refresh")
        if name in ("report", "export"):
            p.add_argument("--from", dest="first", type=dt.date.fromisoformat)
            p.add_argument("--to", dest="last", type=dt.date.fromisoformat)
            p.add_argument("--pi", nargs="?", const="current")
            p.add_argument("--iteration")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if not cfg.enabled("time"):
            raise kc.ContractError("module 'time' is not enabled. Run /asb-time:setup first.")
        if a.cmd == "export":
            text, skipped = export(vault, cfg, *days(vault, cfg, a)[:2])
            print(text, end="")
            print(f"{skipped} line(s) left out", file=sys.stderr)
            return 0
        if a.cmd == "targets":
            out = Targets(vault, cfg).listing()
        elif a.cmd == "meetings":
            day = a.date or dt.date.today()
            out = meetings(vault, cfg, day, load_period(vault, cfg, day, day)[0])
        elif a.cmd == "check":
            out = check(vault, cfg, a.date or dt.date.today(), sys.stdin.read())
        elif a.cmd == "draw":
            out = draw(vault, cfg, a.date or dt.date.today(), a.week, a.mode)
        else:
            first, last, named = days(vault, cfg, a)
            out = {**named, **report(vault, cfg, first, last)}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
