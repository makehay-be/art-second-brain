#!/usr/bin/env python3
"""targets — resolves links to projects and areas.

This file is a twin: the source is shared/scripts/, copies live in each
plugin's scripts/ folder. Edit the source and run scripts/build.py.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_contract as kc  # noqa: E402


def link_name(inner: str) -> str:
    return re.split(r"\\?\||#", inner, maxsplit=1)[0].strip()


class Targets:
    """Resolves links to notes in the projects, areas and archive folders."""

    def __init__(self, vault: Path, cfg: kc.Config):
        self.vault = vault
        self.area = re.compile(rf"^{re.escape(cfg.field_name('type'))}:\s*[\"']?{re.escape(cfg.value('type', 'area'))}[\"']?\s*$", re.M)
        self.active = [cfg.folders["projects"], cfg.folders["areas"]]
        self.by_name: dict[str, list[Path]] = {}
        for folder in (*self.active, cfg.folders["archive"]):
            for path in sorted((vault / folder).rglob("*.md")):
                rel = path.relative_to(vault)
                self.by_name.setdefault(rel.stem.lower(), []).append(rel)

    def resolve(self, name: str) -> Path:
        wanted = name.removesuffix(".md").lower()
        hits = [p for p in self.by_name.get(wanted.rsplit("/", 1)[-1], [])
                if "/" not in wanted or f"/{p.with_suffix('').as_posix()}".lower().endswith(f"/{wanted}")]
        active = [p for p in hits if p.parts[0] in self.active]
        hits = active or hits
        if not hits:
            raise ValueError("no project or area with this name")
        if len(hits) > 1:
            raise ValueError("more than one note with this name: " + ", ".join(p.as_posix() for p in hits))
        return hits[0]

    def listing(self) -> list[str]:
        """Hub notes of projects and areas, and other notes of type area."""
        def fits(p: Path) -> bool:
            if p.parts[0] not in self.active or len(p.parts) < 3:
                return False
            return p.stem == p.parent.name or bool(
                self.area.search((self.vault / p).read_text(encoding="utf-8").partition("\n---")[0]))
        return sorted(p.as_posix() for paths in self.by_name.values() for p in paths if fits(p))
