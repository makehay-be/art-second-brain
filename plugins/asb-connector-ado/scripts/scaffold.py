#!/usr/bin/env python3
"""scaffold — creates vault folders, hub notes and templates from plugin assets.

Never overwrites: a file that already exists is kept and reported. Running it
twice changes nothing the second time.

    scaffold.py init  --vault DIR [--roles architect,po] [--folders JSON]
                      [--dataview] [--templater] [--cli]
        Writes Kit-Config.md (only if no kit-config exists yet).
    scaffold.py plan  --vault DIR --assets DIR [--assets-if COND=DIR ...]
    scaffold.py apply --vault DIR --assets DIR [--assets-if COND=DIR ...]
        plan prints what apply would do, as JSON. apply does it.

plan never writes. To show a plan before consent it also takes the changes that
are not saved yet: [--roles LIST] [--module NAME] and, when the vault has no
Kit-Config.md yet, [--folders JSON] [--dataview] [--templater] [--cli]. The
plan then lists Kit-Config.md as `create` or `update`.

Asset files are rendered:
  - path segments `{inbox}`, `{areas}`, … become the configured folder names;
  - `{{kit:folder:areas}}`, `{{kit:field:role}}`, `{{kit:value:role:architect}}`,
    `{{kit:marker:action}}`,
    `{{kit:today}}` are substituted;
  - `<!--if:COND-->…<!--endif:COND-->` blocks are kept only when COND holds.
    COND is one of: dataview, templater, cli, role-architect, role-po,
    both-roles, module-<name>.
Obsidian's own `{{title}}` / `{{date}}` template placeholders are left alone.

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

KIT_RE = re.compile(r"\{\{kit:([a-z-]+)(?::([A-Za-z-]+))?(?::([A-Za-z-]+))?\}\}")
# A block whose tags sit on their own lines drops those lines; an inline block
# drops only its tags, so surrounding line breaks survive.
IF_LINE_RE = re.compile(r"^<!--if:([a-z-]+)-->\n(.*?)^<!--endif:\1-->\n", re.S | re.M)
IF_INLINE_RE = re.compile(r"<!--if:([a-z-]+)-->(.*?)<!--endif:\1-->", re.S)
SEG_RE = re.compile(r"\{([a-z]+)\}")


def conditions(cfg: kc.Config) -> set[str]:
    out = {k for k, v in cfg.obsidian.items() if v}
    out |= {f"role-{r}" for r in cfg.roles}
    if all(r in cfg.roles for r in kc.ROLES):
        out.add("both-roles")
    out |= {f"module-{m}" for m, on in cfg.modules.items() if on}
    return out


def render(text: str, cfg: kc.Config, conds: set[str]) -> str:
    prev = None
    while prev != text:  # nested conditionals with different keys
        prev = text
        for pattern in (IF_LINE_RE, IF_INLINE_RE):
            text = pattern.sub(lambda m: m.group(2) if m.group(1) in conds else "", text)

    def sub(m: re.Match) -> str:
        kind, a, b = m.group(1), m.group(2), m.group(3)
        if kind == "today":
            return dt.date.today().isoformat()
        if kind == "folder" and a in cfg.folders:
            return cfg.folders[a]
        if kind == "field" and a:
            return cfg.field_name(a)
        if kind == "marker" and a in cfg.markers:
            return cfg.markers[a]
        if kind == "value" and a and b:
            return cfg.value(a, b)
        raise kc.ContractError(f"unknown template placeholder {m.group(0)}")

    return KIT_RE.sub(sub, text)


def render_path(rel: Path, cfg: kc.Config) -> Path:
    def seg(m: re.Match) -> str:
        key = m.group(1)
        if key not in cfg.folders:
            raise kc.ContractError(f"unknown folder key '{{{key}}}' in asset path {rel}")
        return cfg.folders[key]

    return Path(*[SEG_RE.sub(seg, part) for part in rel.parts])


def collect(cfg: kc.Config, assets: Path, extra: list[tuple[str, Path]]) -> list[tuple[Path, str]]:
    conds = conditions(cfg)
    dirs = [assets] + [d for c, d in extra if c in conds]
    out: dict[Path, str] = {}
    for d in dirs:
        for f in sorted(d.rglob("*")):
            if f.is_file() and f.name != ".gitkeep":
                rel = render_path(f.relative_to(d), cfg)
                out.setdefault(rel, render(f.read_text(encoding="utf-8"), cfg, conds))
            elif f.is_file():
                out.setdefault(render_path(f.parent.relative_to(d), cfg) / ".keep-dir", "")
    return sorted(out.items())


def plan(vault: Path, items: list[tuple[Path, str]]) -> list[dict]:
    rows = []
    for rel, content in items:
        if rel.name == ".keep-dir":
            target = vault / rel.parent
            rows.append({"path": str(rel.parent) + "/", "action": "keep" if target.is_dir() else "create-folder"})
            continue
        target = vault / rel
        if not target.exists():
            action = "create"
        elif target.read_text(encoding="utf-8") == content:
            action = "keep"
        else:
            action = "keep-differs"
        rows.append({"path": str(rel), "action": action})
    return rows


def apply(vault: Path, items: list[tuple[Path, str]]) -> list[dict]:
    rows = plan(vault, items)
    for (rel, content), row in zip(items, rows):
        if row["action"] == "create-folder":
            (vault / rel.parent).mkdir(parents=True, exist_ok=True)
        elif row["action"] == "create":
            target = vault / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    return rows


CONFIG_TEMPLATE = """---
title: "Kit configuration"
type: reference
status: active
created: {today}
updated: {today}
tags:
  - meta
---

# Kit configuration

> [!abstract] What this note is
> The single source of truth for the ART second brain plugins: which roles and
> modules are on, the integration level per connector, folder names, and the
> names of your frontmatter fields and values. Every skill reads this block at
> runtime. Edit it with care: invalid JSON stops every skill with a clear error.

## Integration levels

| Level | Meaning |
|---|---|
{levels}

## Configuration

```kit-config
{block}
```
"""


def init(vault: Path, roles: list[str], folders: dict | None, obsidian: dict) -> dict:
    existing = kc.find_config(vault)
    if existing:
        return {"path": str(existing.relative_to(vault)), "action": "keep"}
    raw = kc.default_raw(roles)
    if folders:
        raw["folders"].update(folders)
    raw["obsidian"].update(obsidian)
    kc.validate(raw)
    meta = vault / raw["folders"]["meta"]
    meta.mkdir(parents=True, exist_ok=True)
    note = meta / kc.CONFIG_NOTE
    levels = "\n".join(f"| {k} | {v} |" for k, v in kc.LEVELS.items())
    note.write_text(
        CONFIG_TEMPLATE.format(today=dt.date.today().isoformat(), levels=levels,
                               block=json.dumps(raw, indent=2)),
        encoding="utf-8",
    )
    return {"path": str(note.relative_to(vault)), "action": "create"}


def preview(vault: Path, roles: list[str], module: str | None, folders: dict | None,
            obsidian: dict) -> tuple[kc.Config, list[dict]]:
    """The configuration as it would be after consent, plus its plan row. Writes nothing."""
    note = kc.find_config(vault)
    if note:
        raw = kc.extract_block(note.read_text(encoding="utf-8"))
    else:
        raw = kc.default_raw()
        raw["folders"].update(folders or {})
        raw["obsidian"].update(obsidian)
    before = json.dumps(raw, sort_keys=True)
    for role in roles:
        kc.add_to_raw(raw, role=role)
    if module:
        kc.add_to_raw(raw, module=module)
    cfg = kc.validate(raw)
    if not note:
        rows = [{"path": str(Path(cfg.folders["meta"]) / kc.CONFIG_NOTE), "action": "create"}]
    else:
        changed = json.dumps(raw, sort_keys=True) != before
        rows = [{"path": str(note.relative_to(vault)), "action": "update" if changed else "keep"}]
    return cfg, rows


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("init")
    pi.add_argument("--vault", required=True)
    pi.add_argument("--roles", default="")
    pi.add_argument("--folders", help="JSON object overriding folder names")
    for flag in ("dataview", "templater", "cli"):
        pi.add_argument(f"--{flag}", action="store_true")
    for name in ("plan", "apply"):
        p = sub.add_parser(name)
        p.add_argument("--vault", required=True)
        p.add_argument("--assets", required=True)
        p.add_argument("--assets-if", action="append", default=[], metavar="COND=DIR")
        if name == "plan":
            p.add_argument("--roles", default="")
            p.add_argument("--module")
            p.add_argument("--folders", help="JSON object overriding folder names")
            for flag in ("dataview", "templater", "cli"):
                p.add_argument(f"--{flag}", action="store_true")
    a = ap.parse_args(argv)
    vault = Path(a.vault).resolve()
    try:
        if a.cmd == "init":
            roles = [r for r in a.roles.split(",") if r]
            folders = json.loads(a.folders) if a.folders else None
            obs = {"dataview": a.dataview, "templater": a.templater, "cli": a.cli}
            print(json.dumps([init(vault, roles, folders, obs)], indent=2))
            return 0
        head = []
        if a.cmd == "plan" and (a.roles or a.module):
            roles = [r for r in a.roles.split(",") if r]
            folders = json.loads(a.folders) if a.folders else None
            obs = {f: True for f in ("dataview", "templater", "cli") if getattr(a, f)}
            cfg, head = preview(vault, roles, a.module, folders, obs)
        else:
            cfg = kc.load(vault)
        extra = []
        for spec in a.assets_if:
            cond, _, d = spec.partition("=")
            extra.append((cond, Path(d)))
        items = collect(cfg, Path(a.assets), extra)
        rows = head + plan(vault, items) if a.cmd == "plan" else apply(vault, items)
        print(json.dumps(rows, indent=2))
        return 0
    except kc.ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
