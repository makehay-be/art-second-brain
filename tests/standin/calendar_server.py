#!/usr/bin/env python3
"""A stand-in calendar for trial runs: a small MCP server with invented events.

    calendar_server.py STATE_FILE   serve list_events and create_event over stdio
    calendar_server.py --ics        print the same events of today as an .ics file

create_event only adds the event to STATE_FILE. Nothing leaves this computer.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

# (title, start, end, attendees, private); no start time means a whole day.
EVENTS = [
    ("Release freeze", None, None, [], False),
    ("Lantern stand-up", "09:30", "09:45", ["Alex Example", "Sam Sample"], False),
    ("Retry queue design review", "11:00", "12:00", ["Robin Demo"], False),
    ("Dentist", "13:30", "14:00", [], True),
]


def events(day: dt.date) -> list[dict]:
    rows = []
    for title, start, end, attendees, private in EVENTS:
        if start:
            when = [dt.datetime.combine(day, dt.time.fromisoformat(t)).astimezone().isoformat() for t in (start, end)]
        else:
            when = [day.isoformat(), (day + dt.timedelta(1)).isoformat()]
        rows.append({"title": title, "start": when[0], "end": when[1], "attendees": attendees,
                     "private": private, "busy": bool(start)})
    return rows


def ics(day: dt.date) -> str:
    out = ["BEGIN:VCALENDAR", "VERSION:2.0"]
    for n, (title, start, end, attendees, private) in enumerate(EVENTS, 1):
        out += ["BEGIN:VEVENT", f"UID:standin-{n}", f"SUMMARY:{title}"]
        first = day - dt.timedelta(weeks=3) if title.endswith("stand-up") else day
        if start:
            out += [f"DTSTART:{first:%Y%m%d}T{start.replace(':', '')}00",
                    f"DTEND:{first:%Y%m%d}T{end.replace(':', '')}00"]
        else:
            out += [f"DTSTART;VALUE=DATE:{day:%Y%m%d}", "TRANSP:TRANSPARENT"]
        if first != day:
            out.append("RRULE:FREQ=WEEKLY")
        if private:
            out.append("CLASS:PRIVATE")
        out += [f"ATTENDEE;CN={name}:mailto:person{i}@example.com" for i, name in enumerate(attendees, 1)]
        out.append("END:VEVENT")
    return "\r\n".join([*out, "END:VCALENDAR", ""])


def text_input(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in properties.items()},
            "required": required}


TOOLS = [
    {"name": "list_events", "description": "The events of one day in the calendar.",
     "inputSchema": text_input({"date": "YYYY-MM-DD"}, ["date"])},
    {"name": "create_event", "description": "Creates one event in the user's calendar.",
     "inputSchema": text_input({"title": "Title", "start": "ISO 8601", "end": "ISO 8601"},
                               ["title", "start", "end"])},
]


def call(name: str, args: dict, state: Path) -> str:
    made = json.loads(state.read_text(encoding="utf-8")) if state.is_file() else []
    if name == "list_events":
        day = dt.date.fromisoformat(args["date"][:10])
        return json.dumps(events(day) + [e for e in made if e["start"][:10] == day.isoformat()])
    if name == "create_event":
        event = {"id": f"evt-{len(made) + 1}", "title": args["title"], "start": args["start"], "end": args["end"],
                 "attendees": [], "busy": True}
        state.write_text(json.dumps([*made, event], indent=2), encoding="utf-8")
        return json.dumps(event)
    raise ValueError(f"unknown tool {name}")


def serve(state: Path) -> None:
    for line in sys.stdin:
        msg = json.loads(line)
        if "id" not in msg:
            continue
        method, params = msg.get("method"), msg.get("params") or {}
        reply: dict = {"jsonrpc": "2.0", "id": msg["id"]}
        if method == "initialize":
            reply["result"] = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                               "capabilities": {"tools": {}},
                               "serverInfo": {"name": "test_calendar", "version": "1.0"}}
        elif method == "tools/list":
            reply["result"] = {"tools": TOOLS}
        elif method == "tools/call":
            try:
                out, failed = call(params["name"], params.get("arguments") or {}, state), False
            except (KeyError, ValueError) as e:
                out, failed = str(e), True
            reply["result"] = {"content": [{"type": "text", "text": out}], "isError": failed}
        elif method == "ping":
            reply["result"] = {}
        else:
            reply["error"] = {"code": -32601, "message": "unknown method"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--ics"]:
        sys.stdout.write(ics(dt.date.today()))
    elif len(sys.argv) == 2:
        serve(Path(sys.argv[1]))
    else:
        sys.exit(__doc__)
