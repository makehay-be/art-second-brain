#!/usr/bin/env python3
"""publish — prepares a note for the wiki and keeps the register of published pages.

    publish.py prepare NOTE --vault DIR
        {"title", "markdown", "removed", "note"}: the text that may leave the vault.
    publish.py status (--note PATH | --page ID) --vault DIR
        The register row and saved versions of a published page, or null.
    publish.py record --page ID --version N --title T --space S --note PATH [--url U] --vault DIR
    publish.py save --page ID --version N --vault DIR      (the page text on stdin)
        Keeps the text an update is about to replace.

Only record and save write, both inside the meta folder.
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

REGISTER = "Confluence-pages.md"
BACKUPS = "Confluence-backups"
COLUMNS = ("page", "version", "title", "space", "note", "url", "updated")
PAGE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


# --- preparing a note -------------------------------------------------------

def prepare(text: str, markers: dict[str, str], name: str) -> dict:
    removed: dict[str, int] = {}

    def drop(label: str, pattern: str, body: str, repl="", flags=0) -> str:
        body, n = re.subn(pattern, repl, body, flags=flags)
        if n:
            removed[label] = removed.get(label, 0) + n
        return body

    title = ""
    front = re.match(r"---\n(.*?)\n---[ \t]*(\n|\Z)", text, re.S)
    if front:
        found = re.search(r'^title:[ \t]*["\']?(.*?)["\']?[ \t]*$', front.group(1), re.M)
        title = found.group(1) if found else ""
        text = text[front.end():]
        removed["properties block"] = 1
    text = drop("queries", r"^[ \t]*(```|~~~)[ \t]*(dataview|dataviewjs|tasks|kit-config|base)\b.*?^[ \t]*\1[ \t]*\n?",
                text, flags=re.S | re.M)
    # Code stays as written: set it aside while the rest is cleaned.
    kept: list[str] = []

    def keep(m: re.Match) -> str:
        kept.append(m.group(0))
        return f"\x00{len(kept) - 1}\x00"

    text = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$|`[^`\n]+`", keep, text, flags=re.S | re.M)
    text = drop("private comments", r"%%.*?(%%|\Z)|<!--.*?(-->|\Z)", text, flags=re.S)
    text = drop("embedded files or notes", r"!\[\[[^\]]*\]\]|!\[[^\]]*\]\((?!https?://)[^)]*\)", text)
    text = drop("inline fields", r"[ \t]*(\[[\w -]+::[^\[\]]*(\[\[[^\]]*\]\])?[^\[\]]*\]|\([\w -]+::[^()]*\))", text)
    text = drop("property lines", r"^[ \t]*[\w-]+::[ \t].*\n?", text, flags=re.M)
    text = drop("block ids", r"[ \t]+\^[A-Za-z0-9-]+[ \t]*$", text, flags=re.M)
    if markers:
        letters = "|".join(sorted(map(re.escape, markers.values()), key=len, reverse=True))
        text = drop("journal tags", rf"(?<![\w#/])#({letters})(/[\w-]+)*(?![\w/-])[ \t]?", text)
    text = drop("links to notes (kept as text)", r"\[\[([^\]|#]*)(#[^\]|]*)?(?:\\?\|([^\]]*))?\]\]", text,
                lambda m: m.group(3) or Path(m.group(1)).name or (m.group(2) or "").lstrip("#^"))
    text = drop("links into the vault (kept as text)", r"\[([^\]]+)\]\((?!https?://|mailto:|#)[^)]*\)",
                text, r"\1")
    text = re.sub(r"^(>+)[ \t]*\[!(\w+)\][+-]?[ \t]*(.*)$",
                  lambda m: f"{m.group(1)} **{m.group(3) or m.group(2).capitalize()}**", text, flags=re.M)
    text = re.sub(r"\x00(\d+)\x00", lambda m: kept[int(m.group(1))], text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    heading = re.match(r"#[ \t]+(.+?)[ \t]*(\n|\Z)", text)
    if heading:  # the wiki shows the title itself
        title = title or heading.group(1)
        text = text[heading.end():].strip()
    return {"title": title or name, "markdown": text, "removed": removed}


def note_path(vault: Path, note: str) -> Path:
    path = (vault / note).resolve()
    if not path.is_file() and "/" not in note:  # a note named by its title
        name = note if note.endswith(".md") else f"{note}.md"
        found = [vault / name] if (vault / name).is_file() else [f for f in vault.rglob("*.md") if f.name == name]
        if len(found) > 1:
            paths = ", ".join(sorted(f.relative_to(vault).as_posix() for f in found))
            raise ValueError(f"several notes are called '{note}': {paths}")
        path = found[0].resolve() if found else path
    if not path.is_relative_to(vault.resolve()) or not path.is_file():
        raise ValueError(f"no note '{note}' in the vault")
    return path


# --- register ---------------------------------------------------------------

def meta(vault: Path) -> Path:
    return vault / kc.load(vault).folders["meta"]


def rows(vault: Path) -> list[dict]:
    register = meta(vault) / REGISTER
    if not register.is_file():
        return []
    out = []
    for line in register.read_text(encoding="utf-8").splitlines():
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(cells) == len(COLUMNS) and cells[0] != COLUMNS[0].capitalize() and not set(cells[0]) <= set("-: "):
            out.append(dict(zip(COLUMNS, cells)))
    return out


def saved(vault: Path, page: str) -> list[str]:
    folder = meta(vault) / BACKUPS
    found = [(int(m.group(1)), f) for f in folder.glob("*.txt")
             if (m := re.fullmatch(rf"{re.escape(page)}-v(\d+)\.txt", f.name))]
    return [f.relative_to(vault).as_posix() for _, f in sorted(found)]


def status(vault: Path, page: str | None = None, note: str | None = None) -> dict | None:
    if note:
        note = note_path(vault, note).relative_to(vault.resolve()).as_posix()
    for row in rows(vault):
        if (page and row["page"] == page) or (note and row["note"] == note):
            return {**row, "saved": saved(vault, row["page"])}
    return None


def check_page(page: str) -> str:
    if not PAGE_ID.match(page):
        raise ValueError(f"'{page}' is not a page id")
    return page


def record(vault: Path, values: dict, today: str) -> Path:
    cfg = kc.load(vault)
    check_page(values["page"])
    new = {k: " ".join(str(values.get(k) or "").split()) for k in COLUMNS}
    new["updated"] = today
    new["note"] = note_path(vault, new["note"]).relative_to(vault.resolve()).as_posix()
    table = [r for r in rows(vault) if r["page"] != new["page"]] + [new]

    def row(cells) -> str:
        return "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"

    register = meta(vault) / REGISTER
    created = today
    if register.is_file():
        found = re.search(rf"^{re.escape(cfg.field_name('created'))}: (\S+)", register.read_text(encoding="utf-8"), re.M)
        created = found.group(1) if found else today
    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(
        f'---\n{cfg.field_name("title")}: "Confluence pages"\n'
        f'{cfg.field_name("type")}: {cfg.value("type", "reference")}\n'
        f'{cfg.field_name("status")}: {cfg.value("status", "active")}\n'
        f'{cfg.field_name("created")}: {created}\n{cfg.field_name("updated")}: {today}\n'
        f'{cfg.field_name("tags")}:\n  - meta\n---\n\n# Confluence pages\n\n'
        "The pages published from this vault. Only these may be updated by the publish skill.\n\n"
        + "\n".join([row(c.capitalize() for c in COLUMNS), "|" + "---|" * len(COLUMNS)]
                    + [row(r[c] for c in COLUMNS) for r in table]) + "\n", encoding="utf-8")
    return register


def save(vault: Path, page: str, version: int, text: str) -> Path:
    if status(vault, page=check_page(page)) is None:
        raise ValueError(f"page {page} was not published from this vault")
    if not text.strip():
        raise ValueError("no page text given; nothing saved")
    target = meta(vault) / BACKUPS / f"{page}-v{version}.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return target


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("note")
    p = sub.add_parser("status")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--note")
    group.add_argument("--page")
    p = sub.add_parser("record")
    for key in ("page", "title", "space", "note"):
        p.add_argument(f"--{key}", required=True)
    p.add_argument("--version", required=True, type=int)
    p.add_argument("--url", default="")
    p = sub.add_parser("save")
    p.add_argument("--page", required=True)
    p.add_argument("--version", required=True, type=int)
    for p in sub.choices.values():
        p.add_argument("--vault")
    a = ap.parse_args(argv)
    try:
        vault = kc._resolve_vault(a.vault)
        if a.cmd == "prepare":
            path = note_path(vault, a.note)
            out = prepare(path.read_text(encoding="utf-8"), kc.load(vault).markers, path.stem)
            out["note"] = path.relative_to(vault.resolve()).as_posix()
        elif a.cmd == "status":
            out = status(vault, a.page, a.note)
        elif a.cmd == "record":
            out = record(vault, vars(a), dt.date.today().isoformat()).relative_to(vault).as_posix()
        else:
            out = save(vault, a.page, a.version, sys.stdin.read()).relative_to(vault).as_posix()
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    except (kc.ContractError, ValueError, OSError) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
