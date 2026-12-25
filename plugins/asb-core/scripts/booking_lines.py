#!/usr/bin/env python3
"""booking_lines — reads the booking lines under the time heading of a daily note.

Used by asb-time, and by the calendar connector to see which hours are taken.

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from targets import link_name  # noqa: E402

HEADING = "Time"
LINE_RE = re.compile(r"^\s*[-*] +(.*)$")
RANGE_RE = re.compile(r"^(\d{1,2}):(\d{2})\s*[-\u2013]\s*(\d{1,2}):(\d{2})(?=\s|$)")
DURATION_RE = re.compile(r"^(?:(\d+)h(?:(\d{1,2})m?)?|(\d+)m|(\d+[.,]\d+)h)(?=\s|$)")
FIELD_RE = re.compile(r"\[(for|item|about|ledger)::\s*((?:\[\[[^\]]*\]\]|[^\[\]])*)\]")
LINK_RE = re.compile(r"^\[\[([^\]]+)\]\]$")
PICTURE_RE = re.compile(r"^\s*(?:[-*] +)?!(?:\[\[[^\]]+\]\]|\[[^\]]*\]\([^)]*\))\s*$")
HEADING_RE = re.compile(r"^(#{1,6}) +(.*?)\s*$")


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
