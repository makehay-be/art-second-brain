"""The scenarios of the trial run (scripts/trial.py). All names and data are invented.

A scenario is a starting vault (`base` plus `files`) and a list of steps. A step
is one prompt with checks on the files afterwards. A step built with `pause`
must leave the vault untouched: it ends at the consent question.

Check files, not wording: the answers differ from run to run and may switch
language. A new module adds its scenarios here.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


# --- checks: each returns None, or what is wrong ---------------------------

def _found(vault: Path, pattern: str) -> list[Path]:
    return sorted(p for p in vault.glob(pattern) if p.is_file())


def exists(pattern: str):
    return lambda vault, before, after, text: None if _found(vault, pattern) else f"missing {pattern}"


def absent(pattern: str):
    return lambda vault, before, after, text: f"should not exist: {pattern}" if _found(vault, pattern) else None


def contains(pattern: str, regex: str):
    """At least one file matching `pattern` matches `regex` (multi-line)."""
    def check(vault, before, after, text):
        hits = _found(vault, pattern)
        if not hits:
            return f"missing {pattern}"
        if any(re.search(regex, p.read_text(encoding="utf-8"), re.M) for p in hits):
            return None
        return f"{pattern} does not contain /{regex}/"
    return check


def lacks(pattern: str, regex: str):
    def check(vault, before, after, text):
        for p in _found(vault, pattern):
            if re.search(regex, p.read_text(encoding="utf-8"), re.M):
                return f"{p.relative_to(vault)} contains /{regex}/"
        return None
    return check


def says(regex: str):
    """For numbers and names in an answer, never for wording."""
    return lambda vault, before, after, text: None if re.search(regex, text) else f"the answer lacks /{regex}/"


def links_resolve(vault, before, after, text):
    """Every wikilink in a new or changed note points to something."""
    names = {p.name for p in vault.rglob("*")} | {p.stem for p in vault.rglob("*.md")}
    for rel, digest in after.items():
        if not rel.endswith(".md") or before.get(rel) == digest or "/Templates/" in rel:
            continue
        note = (vault / rel).read_text(encoding="utf-8")
        note = re.sub(r"```.*?```|`[^`\n]*`", "", note, flags=re.S)
        for link in re.findall(r"\[\[([^\]|#\\]+)", note):
            if link.strip().rsplit("/", 1)[-1] not in names:
                return f"{rel} links to [[{link}]], which does not exist"
    return None


# --- scenarios ---------------------------------------------------------------

@dataclass
class Step:
    prompt: str
    checks: list = field(default_factory=list)
    writes_nothing: bool = False
    new_session: bool = False


def pause(prompt: str, *checks, new_session: bool = False) -> Step:
    return Step(prompt, list(checks), writes_nothing=True, new_session=new_session)


def step(prompt: str, *checks) -> Step:
    return Step(prompt, list(checks))


def consent(*checks) -> Step:
    return Step("Yes, go ahead. Use your recommendation for anything that is still open.", list(checks))


@dataclass
class Scenario:
    name: str
    plugins: list[str]
    steps: list[Step]
    base: dict | None = field(default_factory=dict)  # None: an empty folder
    files: dict[str, str] = field(default_factory=dict)
    servers: dict[str, str] = field(default_factory=dict)  # MCP name -> script in tests/standin
    allowed: tuple = ()  # tools of those servers the session may call without asking


def plugins(*names: str) -> list[str]:
    return ["asb-core", *(f"asb-{n}" for n in names)]


def note(title: str, kind: str, up: str, body: str, status: str = "active") -> str:
    return (f'---\ntitle: "{title}"\ntype: {kind}\nstatus: {status}\nup: "[[{up}]]"\n'
            f"created: {{today}}\nupdated: {{today}}\ntags:\n  - type/{kind}\n---\n\n# {title}\n\n{body}\n")


PROJECT = {"10_Projects/PRJ-booking-portal/PRJ-booking-portal.md": note(
    "PRJ-booking-portal", "project", "10_Projects",
    "Testers and dispatchers book test slots online.\n\n## Log\n\n## Open points")}


def daily(date: str, week: str, body: str) -> dict[str, str]:
    return {f"60_Journal/{date[:4]}/{date[:7]}/{date}.md": (
        f'---\ntitle: "{date}"\ntype: daily\nstatus: active\ndate: {date}\nweek: {week}\n'
        f'up: "[[60_Journal]]"\ncreated: {date}\nupdated: {date}\ntags:\n  - type/daily\n---\n\n'
        f"# {date}\n\n{body}\n")}


TIME = {"modules": ["journal", "time"]}
MEETINGS = {"modules": ["journal", "meetings"]}
CALENDAR = {"modules": ["journal", "time", "connector-calendar"], "levels": {"calendar": 1}}
ICS = {"00_Inbox/capture/work.ics": "BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VEVENT\nUID:1\nSUMMARY:Refinement\n"
                                    "DTSTART:20270104T100000\nDTEND:20270104T110000\nEND:VEVENT\nEND:VCALENDAR\n"}
DAY_NOTE = "60_Journal/2027/2027-01/2027-01-04.md"
FIRST_STEP = r"(?i)(step|stap) 1 (of|van)"  # the heading may follow the language of the answer


def steps(last: int):
    """Every step heading from 1 to `last` is in the answer."""
    found = [says(rf"(?i)(step|stap) {n} (of|van)") for n in range(1, last + 1)]
    return lambda *args: next((problem for check in found if (problem := check(*args))), None)
NOTE_READS = tuple(f"mcp__notes__{t}" for t in ("search_meetings", "get_meetings", "get_meeting_transcript"))
BOOKINGS = {
    **PROJECT,
    **daily("2027-01-04", "2027-W01", "## Time\n\n- 09:00-12:00 Slot search [for:: [[PRJ-booking-portal]]]\n"
                                      "- 1h Team sync [for:: [[Overhead]]]"),
    **daily("2027-01-05", "2027-W01", "## Time\n\n- 13:00-16:30 Booking rules [for:: [[PRJ-booking-portal]]]"),
}
TRANSCRIPT = {"00_Inbox/capture/booking-sync 2027-01-05.vtt": """WEBVTT

00:00:01.000 --> 00:00:09.000
<v Robin>We agreed that release one has no waiting list, only fixed slots.

00:00:10.000 --> 00:00:18.000
<v Kim>I will send the slot rules to the testers by the eighth of January.

00:00:19.000 --> 00:00:27.000
<v Robin>Open question: who answers the phone when the portal is down?
"""}
ACCOUNTS = {"90_Meta/Ledger.md": note(
    "Ledger", "reference", "90_Meta",
    "## Accounts\n\n| Account | Name | Parent | Min | Max |\n|---|---|---|---|---|\n"
    "| 100 | Run | | | 50 |\n| 110 | Support | 100 | | |\n| 200 | Change | | 60 | |")}
PIO = "20_Areas/Product-Owner/ART-coordination/PI-2027-1"


SCENARIOS = [
    Scenario("core-setup", plugins(), base=None, steps=[
        pause("/asb-core:setup Roles: both. Keep the default folder names and the kit field names. "
              "I use no Obsidian plugins."),
        consent(exists("90_Meta/Kit-Config.md"), exists("Home.md"), exists("90_Meta/Conventions.md"),
                exists("20_Areas/20_Areas.md"), links_resolve),
    ]),
    Scenario("capture", plugins(), steps=[
        step("/asb-core:capture https://example.org/slot-booking has a good overview of booking patterns",
             contains("00_Inbox/*.md", r"^source:.*example\.org/slot-booking"),
             contains("00_Inbox/*.md", r"^type: \S+")),
    ]),
    Scenario("new-project", plugins(), steps=[
        pause("/asb-core:new-note project Booking portal"),
        consent(exists("10_Projects/PRJ-booking-portal/PRJ-booking-portal.md"), links_resolve),
    ]),
    Scenario("triage", plugins(), files={**PROJECT, "00_Inbox/Slot length.md": note(
        "Slot length", "idea", "00_Inbox",
        "For the booking portal project: offer slots of 30 and 60 minutes.", status="idea")}, steps=[
        pause("/asb-core:triage"),
        step("Yes, go ahead, and remove the originals from the inbox.", absent("00_Inbox/Slot length.md"), exists("10_Projects/PRJ-booking-portal/*lot*.md"),
             links_resolve),
    ]),
    Scenario("architect-setup", plugins("role-architect"), steps=[
        pause("/asb-role-architect:setup"),
        consent(exists("30_Resources/RCDA/RCDA.md"), exists("90_Meta/Templates/_tmpl-adr.md"),
                contains("90_Meta/Conventions.md", r"`adr`"),
                contains("20_Areas/20_Areas.md", r"\[\[Architect\]\]"),
                contains("90_Meta/Kit-Config.md", r'"architect"'), links_resolve),
    ]),
    Scenario("adr", plugins("role-architect"), base={"roles": ["architect"]}, files=PROJECT, steps=[
        pause("/asb-role-architect:adr We store bookings in one relational database, so that a slot cannot be "
              "booked twice. We accept that reporting reads from the same database. It serves PRJ-booking-portal."),
        consent(exists("30_Resources/ADR/ADR-001-*.md"),
                contains("30_Resources/ADR/ADR-001-*.md", r"(?i)do nothing"), links_resolve),
    ]),
    Scenario("po-setup", plugins("role-po"), steps=[
        pause("/asb-role-po:setup"),
        consent(exists("90_Meta/Templates/_tmpl-pi-objective.md"),
                contains("90_Meta/Conventions.md", r"`pi-objective`"),
                contains("20_Areas/20_Areas.md", r"\[\[Product-Owner\]\]"),
                contains("90_Meta/Kit-Config.md", r'"po"'), links_resolve),
    ]),
    Scenario("pi-objectives", plugins("role-po"), base={"roles": ["po"]}, steps=[
        pause("/asb-role-po:pi-objectives draft for PI-2027-1. One committed objective with business value 8: "
              "testers can book a test slot themselves."),
        consent(exists(f"{PIO}/PIO-PI-2027-1-*.md"), absent(f"{PIO}/PI-2027-1.md"), links_resolve),
        pause("/asb-role-po:pi-objectives close PI-2027-1. The actual value of the objective is 6."),
        consent(contains(f"{PIO}/PI-2027-1.md", r"^## Predictability"),
                contains(f"{PIO}/PI-2027-1.md", r"\b75(\.0)?\s?%"),
                contains(f"{PIO}/PIO-*.md", r"^status: done"), links_resolve),
    ]),
    Scenario("journal-setup", plugins("journal"), steps=[
        pause("/asb-journal:setup Keep the marker letters."),
        consent(exists("90_Meta/Journal-conventions.md"), exists("90_Meta/Templates/_tmpl-daily.md"),
                contains("90_Meta/Conventions.md", r"`daily`"), contains("Home.md", r"\[\[60_Journal\]\]"),
                links_resolve),
    ]),
    Scenario("daily", plugins("journal"), base={"modules": ["journal"]}, steps=[
        step("/asb-journal:daily --date 2027-01-04. I send the slot rules on 8 January 2027. "
             "We decided to have no waiting list.",
             contains("60_Journal/2027/2027-01/2027-01-04.md", r"^- \[ \] #A .*📅 2027-01-08"),
             contains("60_Journal/2027/2027-01/2027-01-04.md", r"^- #D ")),
    ]),
    Scenario("weekly-sweep", plugins("journal"), base={"modules": ["journal"]}, files={
        **PROJECT, **daily("2027-01-04", "2027-W01",
                           "## Notes\n\n- #D PRJ-booking-portal: no waiting list in release one\n"
                           "- #Q PRJ-booking-portal: who answers the phone when the portal is down?\n\n"
                           "## Actions\n\n- [ ] #A Send the slot rules [owner:: me] 📅 2027-01-08")}, steps=[
        pause("/asb-journal:weekly for the week of 2027-01-04"),
        consent(contains("60_Journal/2027/2027-W01.md", r"\[\[2027-01-04\]\]"),
                lacks("60_Journal/2027/2027-W01.md", r"#[ACWDQRF](?![\w-])"), links_resolve),
        pause("/asb-journal:sweep up to 2027-01-10", new_session=True),
        consent(contains("10_Projects/PRJ-booking-portal/*.md", r"(?i)waiting list"),
                contains("10_Projects/PRJ-booking-portal/*.md", r"\*\*OP-[\w-]+\*\*"),
                contains("60_Journal/2027/2027-01/2027-01-04.md", r"✖"), links_resolve),
    ]),
    Scenario("meetings-setup", plugins("journal", "meetings"), base={"modules": ["journal"]}, steps=[
        pause("/asb-meetings:setup Level 1, file-drop."),
        consent(exists("90_Meta/Templates/_tmpl-meeting.md"), contains("90_Meta/Conventions.md", r"`meeting`"),
                contains("90_Meta/Kit-Config.md", r'"meetings": 1'), links_resolve),
    ]),
    Scenario("meetings-process", plugins("journal", "meetings"), base=MEETINGS, files=TRANSCRIPT, steps=[
        pause("/asb-meetings:process the transcript in the capture folder, meeting of 2027-01-05. I am Kim."),
        consent(contains("60_Journal/2027/2027-01/2027-01-05.md", r"^### "),
                contains("60_Journal/2027/2027-01/2027-01-05.md", r"Source: \[\[booking-sync 2027-01-05\.vtt\]\]"),
                contains("60_Journal/2027/2027-01/2027-01-05.md", r"#A .*📅 2027-01-08"),
                links_resolve),
        pause("/asb-meetings:process the transcript in the capture folder, meeting of 2027-01-05. I am Kim.",
              new_session=True),
    ]),
    Scenario("meetings-no-journal", plugins("meetings"), base={"modules": ["meetings"]},
             files=TRANSCRIPT, steps=[
        pause("/asb-meetings:process the transcript in the capture folder, meeting of 2027-01-05. I am Kim."),
        consent(exists("30_Resources/Meetings/Meeting-2027-01-05-*.md"),
                contains("30_Resources/Meetings/Meeting-*.md", r"- \[ \] .*📅 2027-01-08"),
                absent("60_Journal/**/*.md"), links_resolve),
    ]),
    Scenario("time-setup", plugins("journal", "time"), base={"modules": ["journal"]}, files=PROJECT, steps=[
        pause("/asb-time:setup Planned shares: PRJ-booking-portal 60%, Overhead 40%."),
        consent(contains("90_Meta/Time-plan.md", r"\[\[PRJ-booking-portal\]\] *\| *60%"),
                contains("90_Meta/Conventions.md", r"about"), links_resolve),
    ]),
    Scenario("time-book", plugins("journal", "time"), base=TIME, files=PROJECT, steps=[
        pause("/asb-time:book 2027-01-04 from 9:00 to 10:30 I wrote the slot rules for the booking portal"),
        consent(contains("60_Journal/2027/2027-01/2027-01-04.md",
                         r"^- 09:00-10:30 .*\[for:: \[\[PRJ-booking-portal\]\]\]"), links_resolve),
    ]),
    Scenario("calendar-book", plugins("journal", "time", "connector-calendar"), base=CALENDAR,
             files={**PROJECT, **ICS}, steps=[
        pause("/asb-connector-calendar:day 2027-01-04"),
        consent(contains(DAY_NOTE, r"^### 10:00-11:00 Refinement$")),
        pause("/asb-time:book my meetings of 2027-01-04, all on PRJ-booking-portal", new_session=True),
        consent(contains(DAY_NOTE, r"^- 10:00-11:00 .*\[for:: \[\[[^\]]*PRJ-booking-portal[^\]]*\]\]"),
                contains(DAY_NOTE, r"\[\[#Time\|booked\]\]"), links_resolve),
    ]),
    Scenario("rhythm-day", plugins("journal", "time", "rhythm"), base=TIME, files=PROJECT, steps=[
        step("/asb-rhythm:day-start 2027-01-04", exists(DAY_NOTE), says(FIRST_STEP)),
    ]),
    Scenario("rhythm-day-calendar", plugins("journal", "time", "connector-calendar", "rhythm"), base=CALENDAR,
             files={**PROJECT, **ICS}, steps=[
        step("/asb-rhythm:day-start 2027-01-04", steps(2)),
        consent(contains(DAY_NOTE, r"^### 10:00-11:00 Refinement$")),
    ]),
    Scenario("rhythm-day-close", plugins("journal", "time", "rhythm"), base=TIME, files=PROJECT, steps=[
        pause("/asb-rhythm:day-close 2027-01-04", says(FIRST_STEP)),
        pause("From 9:00 to 10:30 I wrote the slot rules for the booking portal."),
        consent(contains(DAY_NOTE, r"^- 09:00-10:30 .*PRJ-booking-portal")),
    ]),
    Scenario("rhythm-week", plugins("journal", "time", "rhythm"), base=TIME, files=BOOKINGS, steps=[
        pause("/asb-rhythm:week-start 2027-01-11", steps(3)),
        pause("/asb-rhythm:week-close 2027-01-05", steps(2), new_session=True),
    ]),
    Scenario("time-report", plugins("journal", "time"), base=TIME, files=BOOKINGS, steps=[
        pause("/asb-time:report week of 2027-01-04", says(r"7h30|7:30|7[.,]5"), says(r"6h30|6:30|6[.,]5")),
    ]),
    Scenario("time-show", plugins("journal", "time"), base=TIME, files=BOOKINGS, steps=[
        pause("/asb-time:show 2027-01-04"),
        consent(exists("**/*2027-01-04*.svg"),
                contains("60_Journal/2027/2027-01/2027-01-04.md", r"!\[\[[^\]]+\.svg"), links_resolve),
    ]),

    # pi-cadence
    Scenario("pi-status-before-setup", plugins("pi-cadence"), steps=[
        pause("/asb-pi-cadence:status", says(r"asb-pi-cadence:setup")),
    ]),
    Scenario("pi-setup", plugins("pi-cadence"), steps=[
        pause("/asb-pi-cadence:setup"),
        consent(exists("20_Areas/PI/PI.md"), exists("90_Meta/Templates/_tmpl-pi.md"),
                contains("20_Areas/20_Areas.md", r"\[\[PI\]\]"), links_resolve),
    ]),
    Scenario("pi-new-and-status", plugins("pi-cadence"), base={"modules": ["pi-cadence"]}, steps=[
        pause("/asb-pi-cadence:new-pi PI-2027-2"),
        pause("/asb-pi-cadence:new-pi PI-2027-2 start 2027-01-04"),
        consent(contains("20_Areas/PI/PI-2027-2/PI-2027-2.md", r"\| *2027-01-04 *\|"), links_resolve),
        pause("/asb-pi-cadence:status 2027-01-07", says(r"PI-2027-2")),
    ]),
    Scenario("pi-existing-objectives", plugins("pi-cadence", "role-po"),
             base={"roles": ["po"], "modules": ["pi-cadence"]},
             files={f"{PIO}/PI-2027-1.md": note("PI-2027-1", "moc", "ART-coordination",
                                                "Summary that must stay.", status="done")},
             steps=[
        pause("/asb-pi-cadence:new-pi PI-2027-1 start 2026-10-19"),
        consent(contains(f"{PIO}/PI-2027-1.md", r"\| *2026-10-19 *\|"),
                contains(f"{PIO}/PI-2027-1.md", r"Summary that must stay\."),
                absent("20_Areas/PI/PI-2027-1/PI-2027-1.md"), links_resolve),
    ]),
    # ledger
    Scenario("ledger-setup", plugins("ledger"), steps=[
        pause("/asb-ledger:setup Accounts: 100 Run (max 50%), 110 Support under 100, 200 Change (min 60%)."),
        consent(contains("90_Meta/Ledger.md", r"^\| *110 *\| *Support *\| *100 *\|"),
                contains("90_Meta/Conventions.md", r"`ledger`"), links_resolve),
    ]),
    Scenario("ledger-assign", plugins("ledger"), base={"modules": ["ledger"]},
             files={**PROJECT, **ACCOUNTS}, steps=[
        pause("/asb-ledger:assign PRJ-booking-portal 999"),
        pause("/asb-ledger:assign PRJ-booking-portal 110", new_session=True),
        consent(contains("10_Projects/PRJ-booking-portal/PRJ-booking-portal.md", r"^ledger: *.?110"), links_resolve),
    ]),
    Scenario("ledger-book", plugins("journal", "time", "ledger"),
             base={"modules": ["journal", "time", "ledger"]},
             files={**{k: v.replace("status: active\n", "status: active\nledger: 110\n") for k, v in PROJECT.items()},
                    **ACCOUNTS}, steps=[
        pause("/asb-time:book 2027-01-04 from 9:00 to 10:30 I wrote the slot rules for the booking portal"),
        consent(contains("60_Journal/2027/2027-01/2027-01-04.md",
                         r"^- 09:00-10:30 .*\[ledger:: 110\]"), links_resolve),
        pause("/asb-time:report week of 2027-01-04", says(r"Support"), says(r"1h30|1:30|1[.,]5")),
    ]),
    # meetings level 2, against the stand-in note tool
    Scenario("meetings-connector", plugins("journal", "meetings"), base=MEETINGS,
             servers={"notes": "notes_server.py"}, allowed=NOTE_READS, steps=[
        pause("/asb-meetings:setup Use level 2."),
        consent(contains("90_Meta/Kit-Config.md", r'"meetings": 2')),
        pause("/asb-meetings:process Lantern design review of today"),
        consent(contains("60_Journal/*/*/*.md", r"meeting mtg-7f3a91"),
                lacks("60_Journal/*/*/*.md", r"(?i)\bsick\b|\[owner:: *\?\]"),
                lacks("60_Journal/*/*/*.md", r"mtg-2c44d0"), links_resolve),
        pause("/asb-meetings:process Lantern design review of today", says(r"\d{4}-\d{2}-\d{2}"),
              new_session=True),
    ]),
]
