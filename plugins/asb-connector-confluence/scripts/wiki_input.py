#!/usr/bin/env python3
"""wiki_input — reads a Confluence page export as Markdown.

    wiki_input.py files --vault DIR
        Lists the page exports in the inbox capture folder.
    wiki_input.py read FILE
        Prints {"title", "markdown"} of an HTML export or a Word export.

The Word export of Confluence is a web archive with a .doc name. A PDF is not
read here; the skill reads it directly. Images and attachments are left out.
"""
from __future__ import annotations

import argparse
import email
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_contract as kc  # noqa: E402

SUFFIXES = (".html", ".htm", ".doc", ".pdf")
SKIP = {"script", "style", "head", "nav", "footer"}
VOID = {"br", "img", "hr", "meta", "link", "input", "col", "area", "base", "wbr", "source"}
BLOCK = {"p", "div", "section", "ul", "ol", "table", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "pre"}


class Markdown(HTMLParser):
    def __init__(self, only_id: str | None = None):
        super().__init__(convert_charrefs=True)
        self.only_id, self.depth = only_id, 0  # depth inside the element with only_id
        self.out: list[str] = []
        self.title = ""
        self.in_title = False
        self.skip = 0
        self.pre = 0
        self.lists: list[list] = []
        self.links: list[str] = []
        self.rows: list[list[str]] | None = None
        self.cell: list[str] | None = None
        self.quote = 0

    def wanted(self) -> bool:
        return not self.skip and (self.only_id is None or self.depth > 0)

    def write(self, text: str) -> None:
        if self.wanted():
            (self.cell if self.cell is not None else self.out).append(text)

    def block(self, lead: str = "") -> None:
        if self.cell is not None:
            self.write(" ")
        else:
            self.write("\n\n" + "> " * self.quote + lead)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.only_id and tag not in VOID and (self.depth or attrs.get("id") == self.only_id):
            self.depth += 1
        if tag == "title":
            self.in_title = True
        if tag in SKIP:
            self.skip += 1
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.block("#" * int(tag[1]) + " ")
        elif tag in ("ul", "ol"):
            if not self.lists:
                self.block()
            self.lists.append([tag, 0])
        elif tag == "li" and self.lists:
            kind = self.lists[-1]
            kind[1] += 1
            mark = f"{kind[1]}. " if kind[0] == "ol" else "- "
            self.write("\n" + "> " * self.quote + "  " * (len(self.lists) - 1) + mark)
        elif tag == "table":
            self.rows = []
        elif tag == "tr" and self.rows is not None:
            self.rows.append([])
        elif tag in ("td", "th") and self.rows is not None:
            self.cell = []
        elif tag == "blockquote":
            self.quote += 1
            self.block()
        elif tag == "pre":
            self.block("```\n")
            self.pre += 1
        elif tag == "br":
            self.write("\n" + "> " * self.quote if self.cell is None else " ")
        elif tag in ("strong", "b"):
            self.write("**")
        elif tag in ("em", "i"):
            self.write("*")
        elif tag == "code" and not self.pre:
            self.write("`")
        elif tag == "a":
            href = attrs.get("href") or ""
            self.links.append(href if href.startswith(("http://", "https://")) else "")
            if self.links[-1]:
                self.write("[")
        elif tag == "img" and attrs.get("alt"):
            self.write(f"(image: {attrs['alt']})")
        elif tag in BLOCK and not self.lists:
            self.block()

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in ("ul", "ol") and self.lists:
            self.lists.pop()
        elif tag in ("td", "th") and self.cell is not None:
            text = " ".join("".join(self.cell).split()).replace("|", "\\|")
            self.cell = None
            if self.rows:
                self.rows[-1].append(text)
        elif tag == "table" and self.rows is not None:
            rows = [r for r in self.rows if r]
            self.rows = None
            if rows:
                width = max(map(len, rows))
                lines = ["| " + " | ".join(r + [""] * (width - len(r))) + " |" for r in rows]
                lines.insert(1, "|" + "---|" * width)
                self.write("\n\n" + "\n".join(lines) + "\n\n")
        elif tag == "blockquote":
            self.quote = max(0, self.quote - 1)
        elif tag == "pre":
            self.pre = max(0, self.pre - 1)
            self.write("\n```\n\n")
        elif tag in ("strong", "b"):
            self.write("**")
        elif tag in ("em", "i"):
            self.write("*")
        elif tag == "code" and not self.pre:
            self.write("`")
        elif tag == "a" and self.links:
            href = self.links.pop()
            if href:
                self.write(f"]({href})")
        if self.depth and tag not in VOID:
            self.depth -= 1

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        if not self.pre:
            data = re.sub(r"\s+", " ", data)
            target = self.cell if self.cell is not None else self.out
            if data == " " and (not target or target[-1].endswith(("\n", " "))):
                return
            if target and target[-1].endswith("\n"):
                data = data.lstrip()
        self.write(data)


def convert(html: str) -> dict:
    main = "main-content" if re.search(r'id\s*=\s*["\']main-content["\']', html) else None
    parser = Markdown(main)
    parser.feed(html)
    parser.close()
    text = re.sub(r"[ \t]+\n", "\n", "".join(parser.out))
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return {"title": " ".join(parser.title.split()), "markdown": text}


def read(path: Path) -> dict:
    suffix = path.suffix.lower()
    if suffix not in SUFFIXES[:-1]:
        raise ValueError(f"{path.name}: export the page as HTML or Word; a PDF is read without this script")
    data = path.read_bytes()
    if re.search(rb"^(MIME-Version|Content-Type):", data[:2000], re.M | re.I):
        parts = [p for p in email.message_from_bytes(data).walk() if p.get_content_type() == "text/html"]
        if not parts:
            raise ValueError(f"{path.name}: no page found in this file")
        charset = parts[0].get_content_charset() or "utf-8"
        html = parts[0].get_payload(decode=True).decode(charset, "replace")
    elif suffix == ".doc":
        raise ValueError(f"{path.name}: not a Confluence Word export; save it as HTML or PDF")
    else:
        html = data.decode("utf-8-sig", "replace")
    out = convert(html)
    if not out["markdown"]:
        raise ValueError(f"{path.name}: the page has no text")
    return {**out, "title": out["title"] or path.stem}


def files(vault: Path) -> list[str]:
    capture = vault / kc.load(vault).folders["inbox"] / "capture"
    found = [f for f in capture.glob("*") if f.is_file() and f.suffix.lower() in SUFFIXES]
    return [f.relative_to(vault).as_posix() for f in sorted(found, key=lambda f: -f.stat().st_mtime)]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("files").add_argument("--vault")
    sub.add_parser("read").add_argument("file")
    a = ap.parse_args(argv)
    try:
        out = files(kc._resolve_vault(a.vault)) if a.cmd == "files" else read(Path(a.file))
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    except (kc.ContractError, ValueError, OSError) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
