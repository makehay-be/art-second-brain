#!/usr/bin/env python3
"""kit_contract — reads the vault's kit configuration (the single source).

The configuration lives in the vault, in a ```kit-config fenced JSON block
inside `Kit-Config.md` (in the meta folder, or at the vault root). Skills
read it at runtime. There is no silent fallback: if the block is missing or
invalid, this module raises ContractError and the skill stops loudly.
The vault always wins over plugin defaults.

CLI (used by every skill's Stage 0):
    kit_contract.py check  [--vault DIR] [--module NAME] [--role NAME]
    kit_contract.py show   [--vault DIR]
    kit_contract.py enable [--vault DIR] (--module NAME | --role NAME)
Exit 0 = ok (JSON on stdout), 2 = contract error (message on stderr).

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

CONFIG_NOTE = "Kit-Config.md"
BLOCK_RE = re.compile(r"^```kit-config[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)

KIT_VERSION = 1
ROLES = ("architect", "po")
MODULES = (
    "journal", "meetings", "ledger", "time", "pi-cadence",
    "connector-ado", "connector-confluence", "connector-calendar", "server",
)
# Modules that exist as plugins today. The others are planned.
AVAILABLE_MODULES: tuple[str, ...] = ("journal", "meetings", "ledger", "time", "pi-cadence", "connector-calendar", "connector-confluence", "connector-ado")
INTEGRATIONS = ("meetings", "ado", "confluence", "calendar")
LEVELS = {
    0: "manual (paste into the chat)",
    1: "file-drop (export folder in the vault)",
    2: "connector, read-only (MCP server or script)",
    3: "connector, write (guarded, consent per write)",
    4: "server push (webhook or watcher, needs the server module)",
}
MODULE_REQUIRES = {"time": ["journal"]}
FOLDER_KEYS = ("inbox", "projects", "areas", "resources", "archive", "moc", "meta", "journal")
FIELD_KEYS = ("title", "type", "status", "role", "created", "updated", "review", "up", "related", "source", "tags")
LOGICAL_VALUES = {
    "type": ("moc", "project", "consideration", "area", "permanent", "reference", "idea",
             "procedure", "person", "adr", "nfr", "pi-objective", "backlog"),
    "status": ("idea", "active", "waiting", "done", "archived"),
    "role": ("architect", "po", "shared", "overhead"),
}
# Values a module adds. Required only while that module is on, so a
# configuration written before the module existed stays valid.
MODULE_VALUES = {"journal": {"type": ("daily", "weekly")}, "meetings": {"type": ("meeting",)}}

# Journal marker letters, written as #<letter>. A vault may rename them; a
# configuration without the key uses these.
MARKERS = {"action": "A", "candidate": "C", "waiting": "W", "decision": "D",
           "question": "Q", "risk": "R", "fact": "F"}

# Templates a role's setup skill creates and its skills need. A role can be in
# the configuration (chosen during core setup) before that setup has run.
ROLE_TEMPLATES = {"architect": ("adr", "nfr"), "po": ("pi-objective", "backlog")}


class ContractError(Exception):
    pass


@dataclass
class Config:
    roles: list[str] = field(default_factory=list)
    modules: dict[str, bool] = field(default_factory=dict)
    levels: dict[str, int] = field(default_factory=dict)
    folders: dict[str, str] = field(default_factory=dict)
    fields: dict[str, str] = field(default_factory=dict)
    values: dict[str, dict[str, str]] = field(default_factory=dict)
    obsidian: dict[str, bool] = field(default_factory=dict)
    markers: dict[str, str] = field(default_factory=dict)
    source: str = ""

    def field_name(self, logical: str) -> str:
        return self.fields.get(logical, logical)

    def value(self, kind: str, logical: str) -> str:
        return self.values.get(kind, {}).get(logical, logical)

    def enabled(self, module: str) -> bool:
        return bool(self.modules.get(module))

    def as_dict(self) -> dict:
        return {
            "roles": self.roles, "modules": self.modules, "levels": self.levels,
            "folders": self.folders, "fields": self.fields, "values": self.values,
            "obsidian": self.obsidian, "markers": self.markers, "source": self.source,
        }


def _module_values(kind: str, modules: dict | None = None) -> tuple[str, ...]:
    """Extra values of one kind, for the enabled modules (all modules when None)."""
    return tuple(v for m, kinds in MODULE_VALUES.items()
                 if modules is None or modules.get(m) for v in kinds.get(kind, ()))


def default_raw(roles: list[str] | None = None) -> dict:
    """The kit defaults, as written by the setup skill."""
    return {
        "kit_version": KIT_VERSION,
        "roles": list(roles or []),
        "modules": {m: False for m in MODULES},
        "levels": {i: 0 for i in INTEGRATIONS},
        "folders": {
            "inbox": "00_Inbox", "projects": "10_Projects", "areas": "20_Areas",
            "resources": "30_Resources", "archive": "40_Archive", "moc": "50_MOC",
            "journal": "60_Journal", "meta": "90_Meta",
        },
        "fields": {k: k for k in FIELD_KEYS},
        "values": {kind: {v: v for v in (*vals, *_module_values(kind))} for kind, vals in LOGICAL_VALUES.items()},
        "obsidian": {"dataview": False, "templater": False, "cli": False},
        "markers": dict(MARKERS),
    }


def find_config(vault: Path) -> Path | None:
    for cand in [vault / CONFIG_NOTE, *sorted(vault.glob(f"*/{CONFIG_NOTE}"))]:
        if cand.is_file():
            return cand
    return None


def find_vault(start: str | Path | None = None) -> Path | None:
    p = Path(start or ".").resolve()
    if p.is_file():
        p = p.parent
    for cand in [p, *p.parents]:
        if find_config(cand):
            return cand
    return None


def extract_block(text: str) -> dict:
    m = BLOCK_RE.search(text)
    if not m:
        raise ContractError(f"no ```kit-config block found in {CONFIG_NOTE}")
    try:
        raw = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        raise ContractError(f"the kit-config block is not valid JSON: {e}") from e
    if not isinstance(raw, dict):
        raise ContractError("the kit-config block must be a JSON object")
    return raw


def validate(raw: dict) -> Config:
    errors: list[str] = []
    if raw.get("kit_version") != KIT_VERSION:
        errors.append(f"kit_version must be {KIT_VERSION}, found {raw.get('kit_version')!r}")

    roles = raw.get("roles", [])
    if not isinstance(roles, list) or any(r not in ROLES for r in roles):
        errors.append(f"roles must be a list drawn from {list(ROLES)}, found {roles!r}")

    modules = raw.get("modules", {})
    if not isinstance(modules, dict):
        errors.append("modules must be an object")
        modules = {}
    for k, v in modules.items():
        if k not in MODULES:
            errors.append(f"unknown module '{k}' (known: {', '.join(MODULES)})")
        elif not isinstance(v, bool):
            errors.append(f"module '{k}' must be true or false")
    for mod, needs in MODULE_REQUIRES.items():
        if modules.get(mod):
            for n in needs:
                if not modules.get(n):
                    errors.append(f"module '{mod}' requires module '{n}'")

    levels = raw.get("levels", {})
    if not isinstance(levels, dict):
        errors.append("levels must be an object")
        levels = {}
    for k, v in levels.items():
        if k not in INTEGRATIONS:
            errors.append(f"unknown integration '{k}' (known: {', '.join(INTEGRATIONS)})")
        elif v not in LEVELS:
            errors.append(f"level for '{k}' must be one of {sorted(LEVELS)}, found {v!r}")
        elif v == 4 and not modules.get("server"):
            errors.append(f"level 4 for '{k}' requires module 'server'")

    folders = raw.get("folders", {})
    missing = [k for k in FOLDER_KEYS if k not in folders]
    if missing:
        errors.append(f"folders is missing: {', '.join(missing)}")
    names = [v for v in folders.values() if isinstance(v, str)]
    if len(names) != len(set(names)):
        errors.append("two folder keys point to the same folder")

    fields = raw.get("fields", {})
    unknown = [k for k in fields if k not in FIELD_KEYS]
    if unknown:
        errors.append(f"unknown logical field(s): {', '.join(unknown)}")

    values = raw.get("values", {})
    for kind, logical in LOGICAL_VALUES.items():
        mapping = values.get(kind, {})
        gaps = [v for v in (*logical, *_module_values(kind, modules)) if v not in mapping]
        if gaps:
            errors.append(f"values.{kind} is missing: {', '.join(gaps)}")

    markers = raw.get("markers", {})
    if not isinstance(markers, dict):
        errors.append("markers must be an object")
        markers = {}
    unknown = [k for k in markers if k not in MARKERS]
    if unknown:
        errors.append(f"unknown marker(s): {', '.join(unknown)} (known: {', '.join(MARKERS)})")
    letters = {**MARKERS, **markers}
    bad = [k for k, v in letters.items() if not (isinstance(v, str) and re.fullmatch(r"[A-Za-z]{1,12}", v))]
    if bad:
        errors.append(f"marker(s) {', '.join(bad)} must be 1 to 12 letters, without '#'")
    elif len(set(letters.values())) != len(letters):
        errors.append("two markers use the same letters")

    if errors:
        raise ContractError("kit-config is invalid:\n  - " + "\n  - ".join(errors))

    return Config(
        roles=list(roles),
        modules={m: bool(modules.get(m, False)) for m in MODULES},
        levels={i: int(levels.get(i, 0)) for i in INTEGRATIONS},
        folders=dict(folders),
        fields={k: fields.get(k, k) for k in FIELD_KEYS},
        values={k: dict(v) for k, v in values.items()},
        obsidian={k: bool(v) for k, v in raw.get("obsidian", {}).items()},
        markers=letters,
    )


def add_to_raw(raw: dict, role: str | None = None, module: str | None = None) -> None:
    """Switches one role or module on in a raw configuration (in memory)."""
    if role:
        if role not in ROLES:
            raise ContractError(f"unknown role '{role}'")
        roles = raw.setdefault("roles", [])
        if role not in roles:
            roles.append(role)
    elif module:
        if module not in MODULES:
            raise ContractError(f"unknown module '{module}'")
        raw.setdefault("modules", {})[module] = True
        if module == "journal":
            raw.setdefault("markers", dict(MARKERS))
        for kind, extra in MODULE_VALUES.get(module, {}).items():
            mapping = raw.setdefault("values", {}).setdefault(kind, {})
            for v in extra:
                mapping.setdefault(v, v)
    else:
        raise ContractError("enable needs --role or --module")


def load(vault: str | Path) -> Config:
    v = Path(vault)
    note = find_config(v)
    if not note:
        raise ContractError(
            f"{CONFIG_NOTE} not found in {v} or its top-level folders. "
            "Run the setup skill of the core plugin first: /asb-core:setup"
        )
    cfg = validate(extract_block(note.read_text(encoding="utf-8")))
    cfg.source = str(note)
    return cfg


def write_raw(note: Path, raw: dict) -> None:
    text = note.read_text(encoding="utf-8")
    block = "```kit-config\n" + json.dumps(raw, indent=2) + "\n```"
    new, n = BLOCK_RE.subn(lambda _: block, text, count=1)
    if n != 1:
        raise ContractError(f"no ```kit-config block found in {note}")
    if new != text:
        new = _touch(new, raw.get("fields", {}).get("updated", "updated"))
    note.write_text(new, encoding="utf-8")


def _touch(text: str, key: str) -> str:
    """Sets the date of the last change in the frontmatter, when there is one."""
    head = re.match(r"---\n.*?\n---\n", text, re.S)
    if not head:
        return text
    line = re.compile(rf"^({re.escape(key)}:)[^\n]*$", re.M)
    return line.sub(lambda m: f"{m[1]} {date.today().isoformat()}", head[0], count=1) + text[head.end():]


def _resolve_vault(arg: str | None) -> Path:
    if arg:
        return Path(arg).resolve()
    found = find_vault()
    if not found:
        raise ContractError(
            f"no vault found: no {CONFIG_NOTE} in this folder or above. "
            "Run /asb-core:setup in the vault folder first."
        )
    return found


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "show", "enable"):
        p = sub.add_parser(name)
        p.add_argument("--vault")
        p.add_argument("--module")
        p.add_argument("--role")
    a = ap.parse_args(argv)
    try:
        vault = _resolve_vault(a.vault)
        cfg = load(vault)
        if a.cmd == "enable":
            note = Path(cfg.source)
            raw = extract_block(note.read_text(encoding="utf-8"))
            add_to_raw(raw, a.role, a.module)
            validate(raw)
            write_raw(note, raw)
            cfg = load(vault)
        if a.cmd == "check":
            if a.module and not cfg.enabled(a.module):
                raise ContractError(
                    f"module '{a.module}' is not enabled in {cfg.source}. "
                    "Enable it there (modules) or run that module's setup skill."
                )
            if a.role and a.role not in cfg.roles:
                raise ContractError(
                    f"role '{a.role}' is not enabled in {cfg.source}. "
                    f"Run /asb-role-{a.role}:setup first."
                )
            templates = vault / cfg.folders["meta"] / "Templates"
            missing = [n for t in ROLE_TEMPLATES.get(a.role or "", ())
                       if not (templates / (n := f"_tmpl-{t}.md")).is_file()]
            if missing:
                raise ContractError(
                    f"role '{a.role}' is enabled, but {', '.join(missing)} is missing in {templates}. "
                    f"Run /asb-role-{a.role}:setup first."
                )
        out = {"vault": str(vault), **cfg.as_dict()}
        print(json.dumps(out, indent=2))
        return 0
    except ContractError as e:
        print(f"ContractError: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
