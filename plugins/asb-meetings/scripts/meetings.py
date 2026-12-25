#!/usr/bin/env python3
"""meetings — the deterministic parts of the meetings skills.

    meetings.py files [--vault DIR]
        Lists the meeting files in the inbox capture folder as JSON, with the
        notes that already refer to each one (`processed_in`).
    meetings.py seen REFERENCE [--vault DIR]
        Lists the notes that hold a reference, such as the id of a meeting in a
        note tool, so that it is not processed twice.
    meetings.py read FILE
        Prints a text, Markdown or subtitle file as plain text. Subtitles lose
        their cue numbers and times; speaker names stay.
    meetings.py day [--date YYYY-MM-DD] [--vault DIR]
        Creates the daily note of that day when it is missing (journal on).
    meetings.py note --title TITLE [--date YYYY-MM-DD] [--vault DIR]
        Creates a meeting note from the vault's template. Never overwrites.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import journal as jn  # noqa: E402
import kit_contract as kc  # noqa: E402

SUBTITLES = (".vtt", ".srt")
READABLE = (".txt", ".md", *SUBTITLES)
SUPPORTED = (*READABLE, ".pdf")
VOICE_RE = re.compile(r"<v(?:\.[^\s>]*)?\s+([^>]+)>")
TAG_RE = re.compile(r"</?[A-Za-z][^>]*>|<\d[\d:.]*>")


def decode(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def subtitles(text: str) -> str:
    """One line per speaker turn, or per cue when no speaker is named."""
    turns: list[tuple[str, list[str]]] = []
    last = None
    for block in re.split(r"\n[ \t]*\n", text.replace("\r\n", "\n").replace("\r", "\n")):
        lines = block.split("\n")
        start = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if start is None:  # header, note, style or empty block
            continue
        speaker = ""
        for line in lines[start + 1:]:
            if m := VOICE_RE.search(line):
                speaker = html.unescape(m.group(1)).strip()
            line = html.unescape(TAG_RE.sub("", line)).strip()
            if not line or (speaker, line) == last:  # rolling captions repeat a line
                continue
            last = (speaker, line)
            if speaker and turns and turns[-1][0] == speaker:
                turns[-1][1].append(line)
            else:
                turns.append((speaker, [line]))
    return "\n".join(f"{who}: {' '.join(said)}" if who else " ".join(said) for who, said in turns)


def read_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if not path.is_file():
        raise kc.ContractError(f"{path} does not exist")
    if suffix == ".pdf":
        raise kc.ContractError("a PDF is not read by this script: open it with the Read tool")
    if suffix not in READABLE:
        raise kc.ContractError(f"'{suffix}' files are not supported (known: {', '.join(SUPPORTED)}). "
                               "Save the file as PDF or text, or paste the content.")
    text = decode(path.read_bytes())
    return subtitles(text) if suffix in SUBTITLES else text


def meetings_folder(vault: Path, cfg: kc.Config) -> Path:
    return vault / cfg.folders["resources"] / "Meetings"


def note_texts(vault: Path, cfg: kc.Config) -> list[tuple[str, str]]:
    """The notes a processed meeting can be in, as (path, text)."""
    folders = [meetings_folder(vault, cfg)]
    if cfg.enabled("journal"):
        folders.append(vault / cfg.folders["journal"])
    return [(str(n.relative_to(vault)), n.read_text(encoding="utf-8", errors="replace"))
            for folder in folders for n in sorted(folder.rglob("*.md"))]


def seen(vault: Path, cfg: kc.Config, reference: str) -> list[str]:
    reference = reference.strip()
    if not reference:
        raise kc.ContractError("give the id of the meeting")
    whole = re.compile(rf"(?<![\w-]){re.escape(reference)}(?![\w-])")
    return [rel for rel, text in note_texts(vault, cfg) if whole.search(text)]


def files(vault: Path, cfg: kc.Config) -> list[dict]:
    capture = vault / cfg.folders["inbox"] / "capture"
    found = sorted(p for p in capture.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED
                   and not any(part.startswith(".") for part in p.relative_to(capture).parts))
    notes = note_texts(vault, cfg)
    rows = []
    for p in found:
        # Obsidian writes a link to a Markdown file without its suffix.
        name = p.stem if p.suffix.lower() == ".md" else p.name
        link = re.compile(rf"\[\[(?:[^\]|#]*/)?{re.escape(name)}(?:\.md)?(?:[#|\\][^\]]*)?\]\]", re.I)
        rows.append({"path": str(p.relative_to(vault)), "size": p.stat().st_size,
                     "modified": dt.date.fromtimestamp(p.stat().st_mtime).isoformat(),
                     "processed_in": [rel for rel, text in notes if link.search(text)]})
    return rows


def slug(title: str) -> str:
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    out = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")[:60].strip("-")
    if not out:
        raise kc.ContractError(f"'{title}' gives no usable file name: use letters or digits")
    return out


def new_note(vault: Path, cfg: kc.Config, title: str, day: dt.date) -> dict:
    title = " ".join(title.split())
    target = meetings_folder(vault, cfg) / f"Meeting-{day.isoformat()}-{slug(title)}.md"
    row = {"path": str(target.relative_to(vault)), "action": "keep"}
    if target.exists():
        return row
    template = vault / cfg.folders["meta"] / "Templates" / "_tmpl-meeting.md"
    if not template.is_file():
        raise kc.ContractError(f"template {template} is missing; run /asb-meetings:setup")
    stamped = {cfg.field_name("created"), cfg.field_name("updated")}
    today = dt.date.today().isoformat()
    head, sep, body = template.read_text(encoding="utf-8").partition("\n---\n")
    head = "\n".join(f"{key}: {today}" if (key := line.partition(":")[0]) in stamped else line
                     for line in head.split("\n"))
    head = head.replace("{{title}}", title.replace("\\", "\\\\").replace('"', '\\"'))
    text = head + sep + body.replace("{{title}}", title)
    for old in ("{{date:YYYY-MM-DD}}", "{{date}}"):
        text = text.replace(old, day.isoformat())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return {**row, "action": "create"}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    lst, sn, rd, day, note = (sub.add_parser(n) for n in ("files", "seen", "read", "day", "note"))
    sn.add_argument("reference")
    rd.add_argument("file", type=Path)
    note.add_argument("--title", required=True)
    for p in (day, note):
        p.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today())
    for p in (lst, sn, day, note):
        p.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "read":
            print(read_file(a.file))
            return 0
        vault = kc._resolve_vault(a.vault)
        cfg = kc.load(vault)
        if not cfg.enabled("meetings"):
            raise kc.ContractError("module 'meetings' is not enabled. Run /asb-meetings:setup first.")
        if a.cmd == "files":
            out = files(vault, cfg)
        elif a.cmd == "seen":
            out = seen(vault, cfg, a.reference)
        elif a.cmd == "note":
            out = new_note(vault, cfg, a.title, a.date)
        elif cfg.enabled("journal"):
            out = jn.new_note(vault, cfg, a.date, False)
        else:
            raise kc.ContractError("module 'journal' is off: use `meetings.py note` for this meeting")
        print(json.dumps(out, indent=2))
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
