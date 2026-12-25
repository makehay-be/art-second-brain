#!/usr/bin/env python3
"""agenda — the meetings of one day, from a calendar file or a connector.

    agenda.py files [--vault DIR]
        The .ics files in the inbox capture folder, newest first, as JSON.
    agenda.py day [--date YYYY-MM-DD] (--ics FILE ... | --json FILE) [--vault DIR]
        The events of that day in local time, numbered, and the free slots.
        With the time module, a booking with a start and end makes that time busy.
    agenda.py add [--date YYYY-MM-DD] (--ics FILE ... | --json FILE)
                  [--only 1,3] [--write] [--vault DIR]
        The headings those events get under `## Meetings` in the daily note
        (journal on), with start and end. Only --write changes the note. A heading
        that is already there, with or without an end, is left alone.

--json takes the events a calendar connector returned, as a list of
{"title", "start", "end", "attendees": [], "busy", "private", "cancelled"};
start and end are ISO 8601, or plain dates for a whole day.

The working day, the shortest free slot and the time zone come from the table in
Calendar-settings.md in the meta folder.
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import json
import re
import sys
import zoneinfo
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import booking_lines as bl  # noqa: E402
import journal as jn  # noqa: E402
import kit_contract as kc  # noqa: E402

MODULE = "connector-calendar"
SETTINGS_NOTE = "Calendar-settings.md"
MEETINGS_HEADING = "## Meetings"
# `### HH:MM Title` or `### HH:MM-HH:MM Title`
TIMED_RE = re.compile(r"^### +(\d{1,2}):(\d{2})(?:\s*[-\u2013]\s*\d{1,2}:\d{2})?\s+(.+?)\s*$")
UTC = dt.timezone.utc
WEEKDAYS = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")
RULE_PARTS = {"FREQ", "INTERVAL", "COUNT", "UNTIL", "BYDAY", "BYMONTHDAY", "BYMONTH", "BYSETPOS", "WKST"}
MAX_PERIODS = 100_000
# Outlook and Exchange write Windows zone names.
WINDOWS_ZONES = {
    "utc": "UTC", "gmt standard time": "Europe/London", "greenwich standard time": "Atlantic/Reykjavik",
    "w. europe standard time": "Europe/Berlin", "romance standard time": "Europe/Paris",
    "central europe standard time": "Europe/Budapest", "central european standard time": "Europe/Warsaw",
    "e. europe standard time": "Europe/Chisinau", "fle standard time": "Europe/Helsinki",
    "gtb standard time": "Europe/Athens", "israel standard time": "Asia/Jerusalem",
    "south africa standard time": "Africa/Johannesburg", "russian standard time": "Europe/Moscow",
    "turkey standard time": "Europe/Istanbul", "arabian standard time": "Asia/Dubai",
    "india standard time": "Asia/Kolkata", "singapore standard time": "Asia/Singapore",
    "china standard time": "Asia/Shanghai", "tokyo standard time": "Asia/Tokyo",
    "aus eastern standard time": "Australia/Sydney", "new zealand standard time": "Pacific/Auckland",
    "eastern standard time": "America/New_York", "central standard time": "America/Chicago",
    "mountain standard time": "America/Denver", "pacific standard time": "America/Los_Angeles",
    "atlantic standard time": "America/Halifax", "e. south america standard time": "America/Sao_Paulo",
}


def zone(name: str | None) -> dt.tzinfo | None:
    """The zone of that IANA or Windows name; None when unknown."""
    if not name:
        return None
    name = name.strip().strip('"')
    for cand in (WINDOWS_ZONES.get(name.lower(), name), "/".join(name.split("/")[-2:])):
        try:
            return zoneinfo.ZoneInfo(cand)
        except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
            continue
    return None


def localise(moment: dt.datetime, local: dt.tzinfo | None) -> dt.datetime:
    """An aware or floating time in the local zone (None: the system's)."""
    if moment.tzinfo is None:
        return moment.replace(tzinfo=local) if local else moment.astimezone()
    return moment.astimezone(local)


# -- .ics ---------------------------------------------------------------------

def unfold(text: str) -> list[str]:
    return re.sub(r"\n[ \t]", "", text.replace("\r\n", "\n").replace("\r", "\n")).split("\n")


def split_property(line: str) -> tuple[str, dict[str, str], str]:
    quoted = False
    for i, ch in enumerate(line):
        if ch == '"':
            quoted = not quoted
        elif ch == ":" and not quoted:
            break
    else:
        return line.upper(), {}, ""
    head, value = line[:i], line[i + 1:]
    name, *params = re.findall(r'(?:[^;"]|"[^"]*")+', head) or [""]
    pairs = (p.partition("=") for p in params)
    return name.upper(), {k.upper(): v.strip('"') for k, _, v in pairs}, value


def vevents(text: str) -> list[dict[str, list[tuple[dict, str]]]]:
    events, current, nested = [], None, 0
    for line in unfold(text):
        if not line:
            continue
        name, params, value = split_property(line)
        kind = value.strip().upper()
        if name == "BEGIN" and kind == "VEVENT":
            current, nested = {}, 0
        elif name == "END" and kind == "VEVENT":
            if current is not None:
                events.append(current)
            current = None
        elif current is None:
            continue
        elif name == "BEGIN":  # an alarm inside the event
            nested += 1
        elif name == "END":
            nested -= 1
        elif not nested:
            current.setdefault(name, []).append((params, value))
    return events


def unescape(value: str) -> str:
    return re.sub(r"\\(.)", lambda m: " " if m.group(1) in "nN" else m.group(1), value)


def parse_time(params: dict, value: str, unknown: set[str]) -> dt.date | dt.datetime:
    value = value.strip()
    if len(value) == 8:
        return dt.datetime.strptime(value, "%Y%m%d").date()
    moment = dt.datetime.strptime(value.rstrip("Z"), "%Y%m%dT%H%M%S")
    if value.endswith("Z"):
        return moment.replace(tzinfo=UTC)
    if name := params.get("TZID"):
        if tz := zone(name):
            return moment.replace(tzinfo=tz)
        unknown.add(name)
    return moment  # floating: the local time of the reader


def parse_duration(value: str) -> dt.timedelta:
    m = re.fullmatch(r"\+?P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", value.strip())
    if not m:
        raise ValueError(f"unreadable duration {value!r}")
    w, d, h, mi, s = (int(g or 0) for g in m.groups())
    return dt.timedelta(weeks=w, days=d, hours=h, minutes=mi, seconds=s)


def month_days(year: int, month: int, rule: dict, start: dt.date) -> list[dt.date]:
    """The days a monthly (or yearly) rule names in one month."""
    length = calendar.monthrange(year, month)[1]
    by_day, by_month_day = rule.get("BYDAY"), rule.get("BYMONTHDAY")
    days = set(range(1, length + 1))
    if by_month_day:
        days &= {n if n > 0 else length + 1 + n for n in by_month_day}
    if by_day:
        hit = set()
        for ordinal, weekday in by_day:
            same = [d for d in range(1, length + 1) if dt.date(year, month, d).weekday() == weekday]
            if not ordinal:
                hit.update(same)
            elif -len(same) <= ordinal <= len(same):
                hit.add(same[ordinal - 1 if ordinal > 0 else ordinal])
        days &= hit
    if not by_day and not by_month_day:
        days &= {start.day}
    return [dt.date(year, month, d) for d in sorted(days)]


def parse_rule(text: str) -> dict:
    """Raises ValueError for a rule this script cannot expand."""
    raw = dict(p.split("=", 1) for p in text.strip().upper().split(";") if "=" in p)
    if extra := sorted(set(raw) - RULE_PARTS):
        raise ValueError(f"rule part {', '.join(extra)}")
    if raw.get("FREQ") not in ("DAILY", "WEEKLY", "MONTHLY", "YEARLY"):
        raise ValueError(f"frequency {raw.get('FREQ')}")
    rule: dict = {"FREQ": raw["FREQ"], "INTERVAL": max(1, int(raw.get("INTERVAL", 1)))}
    rule["WKST"] = WEEKDAYS.index(raw.get("WKST", "MO"))
    if "COUNT" in raw:
        rule["COUNT"] = int(raw["COUNT"])
    if "UNTIL" in raw:
        rule["UNTIL"] = parse_time({}, raw["UNTIL"], set())
    if "BYDAY" in raw:
        matches = [re.fullmatch(r"([+-]?\d+)?(MO|TU|WE|TH|FR|SA|SU)", v) for v in raw["BYDAY"].split(",")]
        if not all(matches):
            raise ValueError(f"BYDAY={raw['BYDAY']}")
        rule["BYDAY"] = [(int(m.group(1) or 0), WEEKDAYS.index(m.group(2))) for m in matches]
    for key in ("BYMONTHDAY", "BYMONTH", "BYSETPOS"):
        if key in raw:
            rule[key] = [int(v) for v in raw[key].split(",")]
    if rule["FREQ"] == "YEARLY" and "BYDAY" in rule and "BYMONTH" not in rule:
        raise ValueError("a yearly weekday without a month")
    return rule


def candidates(rule: dict, start: dt.date, period: int) -> tuple[dt.date, list[dt.date]]:
    """(first day of the n-th period, the days the rule names in it)."""
    step = period * rule["INTERVAL"]
    freq = rule["FREQ"]
    if freq == "DAILY":
        day = start + dt.timedelta(days=step)
        days = [day]
        if "BYDAY" in rule and day.weekday() not in {w for _, w in rule["BYDAY"]}:
            days = []
        if "BYMONTHDAY" in rule:
            days = [d for d in days if d in month_days(d.year, d.month, {"BYMONTHDAY": rule["BYMONTHDAY"]}, d)]
        first = day
    elif freq == "WEEKLY":
        first = start - dt.timedelta(days=(start.weekday() - rule["WKST"]) % 7) + dt.timedelta(weeks=step)
        wanted = {w for _, w in rule.get("BYDAY", [(0, start.weekday())])}
        days = [first + dt.timedelta(n) for n in range(7) if (first + dt.timedelta(n)).weekday() in wanted]
    elif freq == "MONTHLY":
        year, month = divmod(start.year * 12 + start.month - 1 + step, 12)
        first = dt.date(year, month + 1, 1)
        days = month_days(year, month + 1, rule, start)
    else:
        first = dt.date(start.year + step, 1, 1)
        days = [d for m in sorted(rule.get("BYMONTH", [start.month]))
                for d in month_days(first.year, m, rule, start)]
    if "BYMONTH" in rule and freq != "YEARLY":
        days = [d for d in days if d.month in rule["BYMONTH"]]
    if "BYSETPOS" in rule:
        days = sorted({days[n - 1 if n > 0 else n] for n in rule["BYSETPOS"] if -len(days) <= n <= len(days) and n})
    return first, days


def occurrences(start: dt.date | dt.datetime, rule: dict, first_wanted: dt.date, last_wanted: dt.date):
    """The starts of a repeating event between two days, both included."""
    timed = isinstance(start, dt.datetime)
    start_day = start.date() if timed else start
    until, count = rule.get("UNTIL"), rule.get("COUNT")
    seen = 0
    for period in range(MAX_PERIODS):
        first, days = candidates(rule, start_day, period)
        if first > last_wanted:
            return
        for day in days:
            if day < start_day:
                continue
            moment = dt.datetime.combine(day, start.timetz()) if timed else day
            if until is not None:
                if not timed or not isinstance(until, dt.datetime):
                    if day > (until.date() if isinstance(until, dt.datetime) else until):
                        return
                elif (moment.replace(tzinfo=None) > until.replace(tzinfo=None) if moment.tzinfo is None
                      or until.tzinfo is None else moment > until):
                    return
            seen += 1
            if count is not None and seen > count:
                return
            if first_wanted <= day <= last_wanted:
                yield moment


def clean(text: str) -> str:
    """A title or name that is safe in a heading and a link."""
    return " ".join(re.sub(r"[\[\]#|^`<>]", " ", text).split())


def attendee(params: dict, value: str) -> str:
    return clean(params.get("CN") or re.sub(r"(?i)^mailto:", "", value).split("@")[0])


def key_of(moment: dt.date | dt.datetime) -> str:
    if isinstance(moment, dt.datetime):
        return moment.astimezone(UTC).isoformat() if moment.tzinfo else moment.isoformat()
    return moment.isoformat()


def overlaps_day(event: dict, day: dt.date, local) -> bool:
    start, end = event["start"], event["end"]
    if event["all_day"]:
        return start <= day < end
    lo = localise(dt.datetime.combine(day, dt.time()), local)
    hi = localise(dt.datetime.combine(day + dt.timedelta(1), dt.time()), local)
    return start < hi and (end > lo or start >= lo)


def read_ics(paths: list[Path], day: dt.date, local) -> tuple[list[dict], list[str]]:
    """(events that touch that day, what could not be read)."""
    found: dict[tuple, dict] = {}
    moved: set[tuple] = set()
    repeating, problems, unknown = [], [], set()
    for path in paths:
        if not path.is_file():
            raise kc.ContractError(f"{path} does not exist")
        data = path.read_bytes()
        items = vevents(data.decode("utf-8-sig", errors="replace"))
        if not items and b"BEGIN:VCALENDAR" not in data:
            raise kc.ContractError(f"{path.name} is not a calendar file (.ics)")
        for raw in items:
            def one(name: str, default: str = "") -> str:
                return raw[name][0][1] if name in raw else default

            title = clean(unescape(one("SUMMARY"))) or "(no title)"
            private = one("CLASS").upper() in ("PRIVATE", "CONFIDENTIAL")
            label = "(private)" if private else f"'{title}'"
            try:
                start = parse_time(*raw["DTSTART"][0], unknown)
                if "DTEND" in raw:
                    length = parse_time(*raw["DTEND"][0], unknown) - start
                elif "DURATION" in raw:
                    length = parse_duration(one("DURATION"))
                else:
                    length = dt.timedelta(days=0 if isinstance(start, dt.datetime) else 1)
                recurrence = parse_time(*raw["RECURRENCE-ID"][0], unknown) if "RECURRENCE-ID" in raw else None
            except (KeyError, ValueError, TypeError):
                problems.append(f"{label} has no readable start or end")
                continue
            uid = one("UID") or f"{title} {one('DTSTART')}"
            event = {
                "uid": uid, "title": title, "start": start, "length": length,
                "private": private,
                "busy": one("TRANSP").upper() != "TRANSPARENT",
                "cancelled": one("STATUS").upper() == "CANCELLED",
                "attendees": [n for p, v in raw.get("ATTENDEE", [])
                              if p.get("CUTYPE", "").upper() not in ("ROOM", "RESOURCE") and (n := attendee(p, v))],
            }
            if recurrence is not None:
                moved.add((uid, key_of(recurrence)))
                found[(uid, key_of(start))] = event
                continue
            if "RRULE" not in raw and "RDATE" not in raw:
                found[(uid, key_of(start))] = event
                continue
            repeating.append((event, raw))
    for event, raw in repeating:
        start = event["start"]
        excluded, starts = set(), [start]
        try:
            for params, value in raw.get("EXDATE", []):
                excluded.update(key_of(parse_time(params, v, unknown)) for v in value.split(","))
            reach = dt.timedelta(days=event["length"].days + 2)
            if "RRULE" in raw:
                starts = list(occurrences(start, parse_rule(raw["RRULE"][0][1]), day - reach,
                                          day + dt.timedelta(2)))
            for params, value in raw.get("RDATE", []):
                starts += [parse_time(params, v.split("/")[0], unknown) for v in value.split(",")]
        except (ValueError, TypeError, OverflowError) as e:
            name = "(private)" if event["private"] else f"'{event['title']}'"
            problems.append(f"{name} repeats in a way this script cannot expand ({e})")
            continue
        for moment in starts:
            key = (event["uid"], key_of(moment))
            if key[1] not in excluded and key not in moved:
                found[key] = {**event, "start": moment}
    events = []
    for event in found.values():
        start, length = event["start"], event.pop("length")
        all_day = not isinstance(start, dt.datetime)
        if all_day:
            end = start + max(length, dt.timedelta(1))
        else:
            start = localise(start, local)
            end = (start.astimezone(UTC) + length).astimezone(local)
        event.update(start=start, end=end, all_day=all_day)
        if not event.pop("cancelled") and overlaps_day(event, day, local):
            events.append(event)
    problems += [f"unknown time zone '{name}': its times are read as local time" for name in sorted(unknown)]
    return events, problems


# -- connector ----------------------------------------------------------------

def read_json(path: Path, day: dt.date, local) -> tuple[list[dict], list[str]]:
    try:
        rows = json.loads(sys.stdin.read() if str(path) == "-" else path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise kc.ContractError(f"cannot read the events: {e}") from e
    if not isinstance(rows, list):
        raise kc.ContractError("the events must be a JSON list")
    events, problems = [], []
    for row in rows:
        try:
            title = clean(str(row.get("title") or "")) or "(no title)"
            if row.get("cancelled"):
                continue
            all_day = len(str(row["start"])) == 10
            if all_day:
                start = dt.date.fromisoformat(row["start"])
                end = dt.date.fromisoformat(str(row.get("end") or row["start"])[:10])
                end = max(end, start + dt.timedelta(1))
            else:
                start, end = (localise(dt.datetime.fromisoformat(str(row[k]).replace("Z", "+00:00")), local)
                              for k in ("start", "end"))
            event = {"title": title, "start": start, "end": end, "all_day": all_day,
                     "private": bool(row.get("private")), "busy": bool(row.get("busy", True)),
                     "attendees": [n for a in row.get("attendees") or [] if (n := clean(str(a)))]}
        except (AttributeError, KeyError, ValueError, TypeError):
            problems.append(f"unreadable event: {json.dumps(row)[:80]}")
            continue
        if overlaps_day(event, day, local):
            events.append(event)
    return events, problems


# -- the day ------------------------------------------------------------------

def settings(vault: Path, cfg: kc.Config) -> dict:
    out = {"start": dt.time(9), "end": dt.time(17), "slot": 30, "zone": None, "problems": []}
    note = vault / cfg.folders["meta"] / SETTINGS_NOTE
    if not note.is_file():
        return out
    for line in note.read_text(encoding="utf-8").split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cells) < 2:
            continue
        key, value = cells[0].lower(), cells[1]
        try:
            if key == "working day":
                a, b = (dt.time.fromisoformat(v.strip().zfill(5)) for v in value.split("-"))
                if a >= b:
                    raise ValueError
                out["start"], out["end"] = a, b
            elif key == "shortest free slot":
                out["slot"] = int(value.split()[0])
            elif key == "time zone" and value:
                if not (tz := zone(value)):
                    raise ValueError
                out["zone"] = tz
        except (ValueError, IndexError):
            out["problems"].append(f"{SETTINGS_NOTE}: cannot read '{key}': {value!r}")
    return out


def booked_time(vault: Path, cfg: kc.Config, day: dt.date) -> tuple[list, int]:
    """(bookings of that day with a start and end, how many only have a duration)."""
    path = jn.note_path(vault, cfg, day, False)
    if not path.is_file():
        return [], 0
    found = bl.parse_lines(day, bl.time_lines(path.read_text(encoding="utf-8")))[0]
    timed = sorted((b for b in found if b.start is not None), key=lambda b: b.start)
    return timed, len(found) - len(timed)


def free_slots(events: list[dict], day: dt.date, conf: dict, booked: list = ()) -> list[dict]:
    at = lambda t: localise(dt.datetime.combine(day, t), conf["zone"])  # noqa: E731
    cursor, close = at(conf["start"]), at(conf["end"])
    midnight = dt.datetime.combine(day, dt.time())
    busy = [(e["start"], e["end"]) for e in events if e["busy"] and not e["all_day"]]
    busy += [tuple(localise(midnight + dt.timedelta(minutes=m), conf["zone"]) for m in (b.start, b.end))
             for b in booked]
    busy.sort()
    slots = []
    for start, end in [*busy, (close, close)]:
        upto = min(start, close)
        if (upto - cursor) >= dt.timedelta(minutes=conf["slot"]):
            slots.append({"start": f"{cursor:%H:%M}", "end": f"{upto.astimezone(cursor.tzinfo):%H:%M}",
                          "minutes": int((upto - cursor).total_seconds() // 60)})
        cursor = max(cursor, end.astimezone(cursor.tzinfo))
    return slots


def clock(moment: dt.datetime, day: dt.date) -> str:
    """The time on that day; an earlier start or a later end is cut to the day."""
    if moment.date() < day:
        return "00:00"
    return "24:00" if moment.date() > day else f"{moment:%H:%M}"


def day_view(vault: Path, cfg: kc.Config, day: dt.date, ics: list[Path], js: Path | None) -> tuple[dict, list[dict]]:
    conf = settings(vault, cfg)
    local = conf["zone"]
    events, problems = read_ics(ics, day, local) if ics else read_json(js, day, local)
    events.sort(key=lambda e: (not e["all_day"], e["start"] if not e["all_day"] else dt.datetime.min, e["title"]))
    rows = []
    for n, e in enumerate(events, 1):
        rows.append({"n": n, "title": e["title"], "all_day": e["all_day"],
                     "start": None if e["all_day"] else clock(e["start"], day),
                     "end": None if e["all_day"] else clock(e["end"], day),
                     "attendees": e["attendees"], "busy": e["busy"], "private": e["private"]})
    booked, unplaced = booked_time(vault, cfg, day) if cfg.enabled("time") else ([], 0)
    if unplaced:
        problems.append(f"{unplaced} booking(s) without a start and end: not counted as busy")
    view = {"date": day.isoformat(), "events": rows, "free": free_slots(events, day, conf, booked),
            "problems": conf["problems"] + problems}
    if cfg.enabled("time"):
        view["booked"] = [{"start": f"{b.start // 60:02d}:{b.start % 60:02d}",
                           "end": f"{b.end // 60:02d}:{b.end % 60:02d}", "text": b.description} for b in booked]
    return view, rows


def heading_of(row: dict) -> str:
    end = f"-{row['end']}" if row["end"] > row["start"] else ""
    return f"### {row['start']}{end} {row['title']}"


def same_meeting(line: str, row: dict) -> bool:
    """Start and title name a meeting; a heading is never renamed for another end."""
    m = TIMED_RE.match(line.strip())
    return bool(m) and (f"{int(m.group(1)):02d}:{m.group(2)}", m.group(3).casefold()) == (row["start"],
                                                                                          row["title"].casefold())


def add_headings(text: str, rows: list[dict]) -> tuple[str, list[str], list[str]]:
    """(new note text, headings added, headings that were there already)."""
    lines = text.split("\n")
    added, kept = [], []
    for row in rows:
        fenced, section, end, subs = False, None, len(lines), []
        for i, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            if fenced:
                continue
            if section is None:
                if line.strip().lower() == MEETINGS_HEADING.lower():
                    section = i
            elif re.match(r"#{1,2} ", line):
                end = i
                break
            elif line.startswith("### "):
                subs.append(i)
        heading = heading_of(row)
        if there := next((lines[i].strip() for i in subs if same_meeting(lines[i], row)), None):
            kept.append(there)
            continue
        block = [heading, ""]
        if row["attendees"]:
            block += [f"Attendees: {', '.join(row['attendees'])}", ""]
        if section is None:
            at = next((i for i, line in enumerate(lines) if line.strip().lower() == "## reflections"), len(lines))
            block = [MEETINGS_HEADING, "", *block]
        else:
            later = [i for i in subs if (m := re.match(r"### (\d{1,2}):(\d{2})", lines[i]))
                     and f"{int(m.group(1)):02d}:{m.group(2)}" > row["start"]]
            at = later[0] if later else end
        head, tail = lines[:at], lines[at:]
        while head and not head[-1].strip():
            head.pop()
        lines = [*head, "", *block, *tail]
        if not tail:
            lines = [*head, "", *block]
        added.append(heading)
    return "\n".join(lines), added, kept


def add(vault: Path, cfg: kc.Config, day: dt.date, rows: list[dict], only: set[int] | None, write: bool) -> dict:
    if not cfg.enabled("journal"):
        raise kc.ContractError("module 'journal' is off: the meetings are only shown, not written")
    if only and (bad := only - {r["n"] for r in rows}):
        raise kc.ContractError(f"no event number {', '.join(map(str, sorted(bad)))} on {day}")
    # A whole day has no time; a private event is written only when it is named.
    chosen = [r for r in rows if not r["all_day"] and (r["n"] in only if only else not r["private"])]
    path = jn.note_path(vault, cfg, day, False)
    if write:
        jn.new_note(vault, cfg, day, False)
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    new, added, kept = add_headings(text, chosen)
    if write and added:
        stamp = f"{cfg.field_name('updated')}:"
        head, sep, body = new.partition("\n---\n")
        head = "\n".join(f"{stamp} {dt.date.today().isoformat()}" if line.startswith(stamp) else line
                         for line in head.split("\n"))
        path.write_text(head + sep + body, encoding="utf-8")
    return {"note": path.relative_to(vault).as_posix(), "added": added, "kept": kept, "written": write,
            "left_out": [r["title"] if not r["private"] else "(private)" for r in rows if r not in chosen]}


def ics_files(vault: Path, cfg: kc.Config) -> list[dict]:
    capture = vault / cfg.folders["inbox"] / "capture"
    found = sorted((p for p in capture.rglob("*") if p.is_file() and p.suffix.lower() == ".ics"),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    return [{"path": p.relative_to(vault).as_posix(),
             "modified": dt.date.fromtimestamp(p.stat().st_mtime).isoformat()} for p in found]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    lst, view, write = (sub.add_parser(n) for n in ("files", "day", "add"))
    for p in (view, write):
        p.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
        source = p.add_mutually_exclusive_group(required=True)
        source.add_argument("--ics", type=Path, nargs="+")
        source.add_argument("--json", type=Path)
    write.add_argument("--only", help="event numbers, comma separated")
    write.add_argument("--write", action="store_true")
    for p in (lst, view, write):
        p.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if not cfg.enabled(MODULE):
            raise kc.ContractError(f"module '{MODULE}' is not enabled. Run /asb-connector-calendar:setup first.")
        if a.cmd == "files":
            out = ics_files(vault, cfg)
        else:
            # A relative path is relative to the vault.
            ics = [vault / p for p in a.ics or []]
            js = a.json if a.json is None or str(a.json) == "-" else vault / a.json
            data, rows = day_view(vault, cfg, a.date, ics, js)
            if a.cmd == "day":
                # What a private event is about stays out of the conversation.
                out = {**data, "events": [{**e, "title": "(private)", "attendees": []} if e["private"] else e
                                          for e in data["events"]]}
            else:
                only = {int(n) for n in a.only.split(",")} if a.only else None
                out = {**add(vault, cfg, a.date, rows, only, a.write), "problems": data["problems"]}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    except (kc.ContractError, ValueError) as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
