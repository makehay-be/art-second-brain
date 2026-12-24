#!/usr/bin/env python3
"""lint-leaks: block private and non-English content.

Everything in this repository must be generic (any SAFe organisation) and in
English. The lint runs as a pre-commit hook and in CI.

Two kinds of patterns. The structural ones are in this script, because they
name nothing: home folders. The named ones (organisations, people, internal
tools) would leak the very names they guard against, so they live in a private
file outside the repository: $LEAK_PATTERNS, or else
~/.config/art-second-brain/leak-patterns.txt. One regular expression per line,
matched without case; blank lines and # lines are skipped. Without that file
only the structural patterns and the language check run.

Usage:
    lint-leaks.py              # scan all tracked + staged files
    lint-leaks.py PATH ...     # scan the given files
Exit code 1 on a finding, 2 when the pattern file cannot be used.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()
DEFAULT_PATTERNS = "~/.config/art-second-brain/leak-patterns.txt"

# A home folder of a real account: /Users/<name>, /home/<name>, C:\Users\<name>.
STRUCTURAL = [re.compile(r"(?:/Users/|/home/|[A-Za-z]:\\Users\\)[A-Za-z0-9._-]+")]


class PatternError(Exception):
    pass


def private_patterns() -> list[re.Pattern[str]]:
    named = os.environ.get("LEAK_PATTERNS")
    path = Path(named or DEFAULT_PATTERNS).expanduser()
    if not path.is_file():
        if named:
            raise PatternError(f"LEAK_PATTERNS names a file that does not exist: {path}")
        return []
    if path.resolve().is_relative_to(ROOT):
        raise PatternError(f"the pattern file is inside the repository and would be published: {path}")
    patterns = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            patterns.append(re.compile(line, re.I))
        except re.error as e:
            # The line itself is private: report only where it is.
            raise PatternError(f"{path}:{n}: not a regular expression ({e.msg})") from e
    return patterns

# Dutch heuristic: function words that do not occur in English prose.
DUTCH = re.compile(
    r"\b(het|een|niet|wordt|worden|zijn|naar|deze|voor de|van de|maar|ook|nooit|altijd|"
    r"gebruik|waar|wanneer|zonder|tussen)\b",
    re.I,
)
DUTCH_THRESHOLD = 3  # distinct Dutch words on one line → finding

TEXT_SUFFIXES = {".md", ".py", ".json", ".sh", ".yml", ".yaml", ".txt", ".toml", ""}


def tracked_files() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split("\n")
    return [ROOT / p for p in out if p]


def scan(path: Path, patterns: list[re.Pattern[str]]) -> list[str]:
    if path.suffix not in TEXT_SUFFIXES or not path.is_file():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []
    findings = []
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    for n, line in enumerate(text.split("\n"), 1):
        for pat in patterns:
            m = pat.search(line)
            if m:
                findings.append(f"{rel}:{n}: blocked term '{m.group(0)}'")
        dutch = {w.lower() for w in DUTCH.findall(line)}
        # This script lists the Dutch words itself.
        if len(dutch) >= DUTCH_THRESHOLD and path.resolve() != SELF:
            findings.append(f"{rel}:{n}: looks Dutch ({', '.join(sorted(dutch))})")
    return findings


def main(argv: list[str]) -> int:
    files = [Path(a).resolve() for a in argv] if argv else tracked_files()
    try:
        private = private_patterns()
    except PatternError as e:
        print(f"lint-leaks: {e}")
        return 2
    findings = [f for p in files for f in scan(p, STRUCTURAL + private)]
    for f in findings:
        print(f)
    if findings:
        print(f"\nlint-leaks: {len(findings)} finding(s). Remove private or non-English content.")
        return 1
    note = f"{len(private)} private pattern(s)" if private else "no private pattern file, names are not checked"
    print(f"lint-leaks: {len(files)} file(s) clean ({note}).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
