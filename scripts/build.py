#!/usr/bin/env python3
"""build — copies the shared twins into every plugin, or checks they match.

    build.py          copy shared/scripts/* and shared/references/* into each plugin
    build.py --check  exit 1 if any copy differs from its source (pre-commit, CI)

Source of truth: shared/. Never edit a copy inside plugins/*/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
TWIN_DIRS = ("scripts", "references")


def plugins() -> list[Path]:
    mp = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return [(ROOT / p["source"]).resolve() for p in mp["plugins"]]


def twins() -> list[tuple[Path, Path]]:
    pairs = []
    for plugin in plugins():
        for d in TWIN_DIRS:
            for src in sorted((SHARED / d).glob("*")):
                if src.is_file():
                    pairs.append((src, plugin / d / src.name))
    return pairs


def main(argv: list[str]) -> int:
    check = "--check" in argv
    bad = []
    for src, dst in twins():
        data = src.read_bytes()
        if check:
            if not dst.is_file() or dst.read_bytes() != data:
                bad.append(dst.relative_to(ROOT))
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            if src.suffix == ".py":
                dst.chmod(0o755)
    if bad:
        print("build --check: copies differ from shared/ (run scripts/build.py):")
        for b in bad:
            print(f"  {b}")
        return 1
    print(f"build: {len(twins())} twin(s) {'in sync' if check else 'written'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
