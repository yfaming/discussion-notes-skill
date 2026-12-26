#!/usr/bin/env python3
"""Verify a project's discussions/ folder against the discussion-notes convention.

Checks:
  1. every subdirectory has a sibling .md with the same stem (orphan data dirs)
  2. every discussion file name matches YYYY-MM-DD-slug.md (README.md excluded)
  3. the index README.md exists, has a recognizable header row
     (日期|Date, 议题|Topic, 落地|Landed at), every link points to an existing file,
     and every discussion file is linked from the index
  4. paths in each note's `- 落地：` / `- Landed at:` line exist relative to the project root

Usage: python3 scripts/verify_discussions.py [PROJECT_DIR] [--dir discussions]
Exit code 0 = OK, 1 = problems found.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DATE_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*\.md$")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
LANDING = re.compile(r"^\s*[-*]\s*(?:落地|landed\s+at)\s*[：:]\s*(.+?)\s*$", re.IGNORECASE)
BACKTICK = re.compile(r"`([^`]+)`")
NONE_VALUES = re.compile(r"^(无|none|n/?a|—|-)(\b|（|\(|$)", re.IGNORECASE)
SKIP_TOKEN = ("<", ">", "*", "{", "}")


def _is_placeholder_or_url(token: str) -> bool:
    return any(c in token for c in SKIP_TOKEN) or token.startswith(("http://", "https://", "mailto:"))


def _header_ok(cells: list[str]) -> bool:
    low = [c.strip().lower() for c in cells]
    return (
        any(c in ("日期", "date") for c in low)
        and any(c in ("议题", "topic") for c in low)
        and any(c in ("落地", "landed at", "landed") for c in low)
    )


def check(project: Path, dirname: str = "discussions") -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for <project>/<dirname>."""
    errors: list[str] = []
    warnings: list[str] = []
    disc = project / dirname
    if not disc.is_dir():
        return [f"{disc}: directory not found"], warnings

    # 1. orphan directories / 2. naming
    for d in sorted(p for p in disc.iterdir() if p.is_dir()):
        if not (disc / f"{d.name}.md").exists():
            errors.append(f"orphan directory: {dirname}/{d.name}/ has no {d.name}.md")
    notes = sorted(p for p in disc.glob("*.md") if p.name != "README.md")
    for md in notes:
        if not DATE_NAME.match(md.name):
            errors.append(f"bad file name: {dirname}/{md.name} (expected YYYY-MM-DD-slug.md)")

    # 3. index
    index = disc / "README.md"
    if not index.exists():
        errors.append(f"missing index: {dirname}/README.md")
    else:
        text = index.read_text(encoding="utf-8")
        has_header = False
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("|") and s.endswith("|"):
                cells = [c for c in s.strip("|").split("|")]
                if _header_ok(cells):
                    has_header = True
                    break
        if not has_header:
            errors.append(
                f"index {dirname}/README.md: no table header found (need 日期|Date, 议题|Topic, 落地|Landed at)"
            )
        linked: set[str] = set()
        for m in LINK.finditer(text):
            target = m.group(1).strip().split("#", 1)[0].strip()
            if not target or _is_placeholder_or_url(target):
                continue
            linked.add(target)
            if not (disc / target).exists():
                errors.append(f"index {dirname}/README.md: broken link -> {target}")
        for md in notes:
            if md.name not in linked:
                errors.append(f"not in index: {dirname}/{md.name} is missing from {dirname}/README.md")

    # 4. landing pointers
    for md in notes:
        found = False
        for line in md.read_text(encoding="utf-8").splitlines():
            m = LANDING.match(line)
            if not m:
                continue
            found = True
            value = m.group(1).strip()
            if not value:
                errors.append(f"{dirname}/{md.name}: empty landing pointer")
                continue
            if NONE_VALUES.match(value):
                continue
            tokens = BACKTICK.findall(value)
            if not tokens:
                # bare path fallback (no backticks)
                if "/" in value or value.endswith((".md", ".py", ".sqlite", ".json", ".csv")):
                    tokens = [value]
                else:
                    continue
            for tok in tokens:
                tok = tok.strip().rstrip(".,;:")
                if not tok or _is_placeholder_or_url(tok):
                    continue
                if "/" not in tok and not tok.endswith((".md", ".py", ".sqlite", ".json", ".csv")):
                    continue  # e.g. a cron id or a skill name, not a path
                rel = tok[2:] if tok.startswith("./") else tok
                if not (project / rel).exists():
                    errors.append(f"{dirname}/{md.name}: landing path not found: {tok}")
        if not found:
            warnings.append(f"{dirname}/{md.name}: no 落地 / Landed at line")

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify a project's discussions/ folder.")
    ap.add_argument("project", nargs="?", default=".", help="project root (default: current directory)")
    ap.add_argument("--dir", default="discussions", help="discussions directory name (default: discussions)")
    args = ap.parse_args(argv)
    project = Path(args.project).resolve()
    errors, warnings = check(project, args.dir)
    for w in warnings:
        print(f"WARN  {w}")
    if errors:
        print(f"FAILED ({len(errors)} problem(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {args.dir}/ is consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
