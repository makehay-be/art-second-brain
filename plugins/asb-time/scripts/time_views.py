"""time_views — booked time as SVG pictures, drawn with the standard library.

Used by bookings.py. Knows nothing of the vault: it takes names and minutes,
and gives back the text of an SVG file.
"""
from __future__ import annotations

import datetime as dt
import unicodedata
from dataclasses import dataclass
from xml.sax.saxutils import escape

# Narrow, because a phone scales the picture down to its own width.
WIDTH, PAD = 480, 14
SMALL = 14
INK, SOFT, LINE = "#222222", "#555555", "#dddddd"
# White text is readable on each of these.
COLOURS = ("#3b6fa0", "#b4540a", "#3a7d34", "#8a4f80", "#a83a3a", "#2b7a78", "#7a5c2e", "#5a5a9e")
OTHER_COLOUR = "#5f6368"
SMALL_SHARE = 0.02
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")


@dataclass
class Slot:
    target: str
    text: str
    minutes: int
    start: int | None
    end: int | None


def hours(minutes: int) -> str:
    return f"{minutes // 60}h{minutes % 60:02d}"


def clock(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def text_width(text: str, size: float) -> float:
    """Slightly wide on purpose: the font of the reader is unknown."""
    def share(c: str) -> float:
        if unicodedata.east_asian_width(c) in "WF":
            return 1.05
        if c in " .,:;'|!()[]/-ijlftrI":
            return 0.36
        if c in "ckszvxyJ":
            return 0.54
        return 0.95 if c in "mwMW@%\u2026" else 0.72 if c.isupper() else 0.6
    return size * sum(map(share, text))


def shorten(text: str, size: float, room: float) -> str:
    if text_width(text, size) <= room:
        return text
    while text and text_width(text + "\u2026", size) > room:
        text = text[:-1]
    return text.rstrip() + "\u2026"


def wrap(label: str, items: list[str], size: float, room: float) -> list[str]:
    """Lines of text with the items after the label; an item is never split."""
    lines = [label]
    for i, item in enumerate(items):
        glue = " \u00b7 " if i else " " if label else ""
        longer = lines[-1] + glue + item
        if text_width(longer, size) > room and lines[-1]:
            lines.append(shorten(item, size, room))
        else:
            lines[-1] = shorten(longer, size, room)
    return lines


def _clean(text: str) -> str:
    """Characters that XML does not allow would make the whole file unreadable."""
    return "".join(c for c in text if c >= " " and not "\ud800" <= c <= "\udfff" and c not in "\ufffe\uffff")


def _text(x: float, y: float, text: str, size: int = 13, fill: str = INK, bold: bool = False, anchor: str = "start") -> str:
    weight = ' font-weight="600"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{weight}>'
            f"{escape(_clean(text))}</text>")


def _rect(x: float, y: float, w: float, h: float, fill: str, radius: int = 4) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill}"/>'


def _picture(title: str, total: str, body: list[str], bottom: float,
             notes: list[tuple[str, list[str]]]) -> str:
    """Puts a title above the body and the notes below it, on a light background of its own."""
    y = bottom + 8
    for label, items in notes:
        for line in wrap(label, items, SMALL, WIDTH - 2 * PAD) if items else ():
            y += 19
            body.append(_text(PAD, y, line, SMALL, SOFT))
    height = round(y + PAD)
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" '
        'role="img" font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
        f"<title>{escape(title)}, {escape(total)}</title>",
        _rect(0, 0, WIDTH, height, "#ffffff", 8),
        _text(PAD, 28, title, 17, bold=True),
        _text(WIDTH - PAD, 28, total, 15, anchor="end"),
        *body, "</svg>", ""])


def pick_colours(names: list[str], order: list[str]) -> dict[str, str]:
    """A fixed place in the order gives a fixed colour. When two names would
    share one, the later name takes the next free colour, as long as there is one."""
    place = {name: i for i, name in reversed(list(enumerate(order)))}
    known = sorted((n for n in names if n in place), key=place.get)
    chosen: dict[str, str] = {}
    for i, name in [(place[n], n) for n in known] + list(enumerate(sorted(set(names) - set(known)), len(order))):
        options = [COLOURS[(i + k) % len(COLOURS)] for k in range(len(COLOURS))]
        chosen[name] = next((c for c in options if c not in chosen.values()), options[0])
    return chosen


def lanes(slots: list[Slot]) -> list[tuple[Slot, int, int]]:
    """(slot, lane, number of lanes): overlapping slots get a lane each."""
    out: list[tuple[Slot, int, int]] = []
    group: list[tuple[Slot, int]] = []
    ends: list[int] = []

    def close() -> None:
        out.extend((s, lane, len(ends)) for s, lane in group)
        group.clear()
        ends.clear()

    for slot in sorted(slots, key=lambda s: (s.start, s.end)):
        if ends and slot.start >= max(ends):
            close()
        lane = next((i for i, end in enumerate(ends) if end <= slot.start), len(ends))
        if lane == len(ends):
            ends.append(slot.end)
        else:
            ends[lane] = slot.end
        group.append((slot, lane))
    close()
    return out


def timeline(day: dt.date, slots: list[Slot], order: list[str]) -> str:
    totals: dict[str, int] = {}
    for s in slots:
        totals[s.target] = totals.get(s.target, 0) + s.minutes
    placed = [s for s in slots if s.start is not None]
    # Rows in the order in which the day went; targets without a time come last.
    names = list(dict.fromkeys([s.target for s in sorted(placed, key=lambda s: s.start)] + list(totals)))
    colours = pick_colours(names, order)
    # The name stands above the bars, so that the hours get the full width.
    left, right, bar = PAD + 18, WIDTH - PAD - 18, 28
    tops, bottom = [], 72 if placed else 48
    for name in names:
        tops.append(bottom)
        bottom += 56 if any(s.target == name for s in placed) else 24
    bottom -= 6
    body, unnamed, cut = [], [], []
    if placed:
        first = min(s.start for s in placed) // 60
        last = max(-(-max(s.end for s in placed) // 60), first + 1)

        def x(minute: float) -> float:
            return left + (minute - first * 60) * (right - left) / ((last - first) * 60)

        step = next(n for n in (1, 2, 3, 4, 6) if (x(60) - x(0)) * n >= 48)
        for h in range(first, last + 1, step):
            body += [f'<line x1="{x(h * 60):.1f}" y1="64" x2="{x(h * 60):.1f}" y2="{bottom}" stroke="{LINE}"/>',
                     _text(x(h * 60), 58, clock(h * 60), SMALL, SOFT, anchor="middle")]
    for name, y in zip(names, tops):
        total = hours(totals[name])
        label = shorten(name, 15.5, WIDTH - 2 * PAD - text_width(total, SMALL) - 20)
        if label != name:
            cut.append(name)
        # A white band keeps the hour lines out of the text.
        body += [_rect(PAD, y - 1, text_width(label, 15.5) + text_width(total, SMALL) + 12, 19, "#ffffff", 0),
                 f'<text x="{PAD}" y="{y + 13}" font-size="15" font-weight="600" fill="{INK}">{escape(_clean(label))}'
                 f'<tspan dx="8" font-size="{SMALL}" font-weight="400" fill="{SOFT}">{total}</tspan></text>']
        for s, lane, count in lanes([s for s in placed if s.target == name]):
            height = bar / count
            width = max(x(s.end) - x(s.start) - 2, 1.5)
            at = y + 20 + lane * height
            body.append(_rect(x(s.start) + 1, at, width, height - (1 if count > 1 else 0),
                              colours[name], 4 if count == 1 else 2))
            size = SMALL if count == 1 else 12
            if height >= 14 and text_width(s.text, size) + 9 <= width:
                body.append(_text(x(s.start) + 7, at + height / 2 + size * 0.35, s.text, size, "#ffffff"))
            else:
                unnamed.append(s)
    notes = [
        ("", [f"{clock(s.start)}-{clock(s.end)} {s.text}" for s in sorted(unnamed, key=lambda s: (s.start, s.end))]),
        ("Without a time:", [f"{s.text} {hours(s.minutes)} ({s.target})" for s in slots if s.start is None]),
        ("Full names:", cut)]
    return _picture(f"{DAYS[day.weekday()]} {day.day} {MONTHS[day.month - 1]} {day.year}",
                    f"{hours(sum(totals.values()))} booked", body, bottom, notes)


def squarify(sizes: list[float], x: float, y: float, w: float, h: float) -> list[tuple[float, float, float, float]]:
    """Boxes (x, y, width, height) with these areas, largest first, as square as possible."""
    scale = w * h / sum(sizes)
    todo, out = [s * scale for s in sizes], []

    def worst(row: list[float], side: float) -> float:
        thick = sum(row) / side
        return max(max(thick / (a / thick), (a / thick) / thick) for a in row)

    while todo:
        side, n = min(w, h), 1
        while n < len(todo) and worst(todo[:n + 1], side) <= worst(todo[:n], side):
            n += 1
        row, todo = todo[:n], todo[n:]
        thick, at = sum(row) / side, 0.0
        for area in row:
            length = area / thick
            out.append((x, y + at, thick, length) if w >= h else (x + at, y, length, thick))
            at += length
        if w >= h:
            x, w = x + thick, w - thick
        else:
            y, h = y + thick, h - thick
    return out


def treemap(monday: dt.date, targets: list[tuple[str, int, float]], not_worked: list[tuple[str, int]],
            order: list[str]) -> str:
    """targets: (name, minutes, share of the time worked in %), only time worked."""
    worked = sum(m for _, m, _ in targets)
    small = [t for t in targets if t[1] < SMALL_SHARE * worked]
    if len(small) < 2:
        small = []
    colours = pick_colours([n for n, _, _ in targets], order)
    boxes = [(n, m, share, colours[n]) for n, m, share in targets if (n, m, share) not in small]
    boxes.sort(key=lambda b: (-b[1], b[0]))
    if small:
        rest = sum(m for _, m, _ in small)
        boxes.append(("Other", rest, round(100 * rest / worked, 1), OTHER_COLOUR))
        boxes.sort(key=lambda b: -b[1])
    top, height, body, numbered, narrow, cut = 44, 250, [], [], [], []
    places = squarify([m for _, m, _, _ in boxes], PAD, top, WIDTH - 2 * PAD, height)
    for (name, minutes, share, colour), (x, y, w, h) in zip(boxes, places):
        w, h = max(w - 3, 1), max(h - 3, 1)
        body.append(_rect(x, y, w, h, colour))
        amount = f"{hours(minutes)} \u00b7 {share:g}%"
        label = shorten(name, 16.5, w - 18)
        if h >= 54 and text_width(amount, 14) + 18 <= w and len(label) >= min(len(name), 8):
            body += [_text(x + 10, y + 24, label, 16, "#ffffff", bold=True), _text(x + 10, y + 44, amount, 14, "#ffffff")]
            if label != name:
                cut.append(name)
        elif min(w / len(number := str(len(numbered) + 1)), h) >= 12:  # its name is under the picture
            numbered.append(f"{number}: {name} {amount}")
            body.append(_text(x + w / 2, y + h / 2 + 5, number, SMALL, "#ffffff", bold=True, anchor="middle"))
        else:
            narrow.append(f"{name} {amount}")
    notes = [("", numbered), ("Too narrow for a number:", narrow), ("Other:", [f"{n} {hours(m)}" for n, m, _ in small]),
             ("Full names:", cut), ("Not worked:", [f"{n} {hours(m)}" for n, m in not_worked])]
    year, week, _ = monday.isocalendar()
    return _picture(f"Week {week}, {year}", f"{hours(worked)} worked", body, top + height - 3, notes)
