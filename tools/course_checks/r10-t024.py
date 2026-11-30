#!/usr/bin/env python3
"""Check the assigned French podcast entries and category headings."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "casts/free-podcasts-screencasts-fr.md"
EXPECTED = {
    "Le podcast AWS en français": "Cloud computing",
    "Les Cast Codeurs Podcast": "Java",
    "Artisan Developpeur": "Langage Agnostique",
}
HEADING = re.compile(r"^\s*###\s+(.+?)\s*$")
ENTRY = re.compile(r"^\s*\*\s+\[(?P<title>[^\]]+)\]\((?P<url>https?://[^\s)]+)\)")


def inspect_markdown(text: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Return (problems, selected entries), retaining one-based source lines."""
    headings: dict[str, list[int]] = defaultdict(list)
    selected: dict[str, list[dict[str, object]]] = defaultdict(list)
    current_heading: str | None = None
    for line_number, line in enumerate(text.splitlines(), 1):
        heading_match = HEADING.match(line)
        if heading_match:
            current_heading = heading_match.group(1).strip()
            headings[current_heading.casefold()].append(line_number)
            continue
        entry_match = ENTRY.match(line)
        if entry_match:
            title = entry_match.group("title").strip()
            if title in EXPECTED:
                selected[title].append({
                    "title": title,
                    "url": entry_match.group("url"),
                    "category": current_heading,
                    "line": line_number,
                })

    problems: list[dict[str, object]] = []
    for normalized, lines in headings.items():
        if len(lines) > 1:
            problems.append({
                "kind": "repeated-heading",
                "heading": normalized,
                "lines": lines,
                "message": f"Category heading appears more than once on lines {', '.join(map(str, lines))}.",
            })

    for title, expected_category in EXPECTED.items():
        matches = selected.get(title, [])
        if not matches:
            problems.append({
                "kind": "missing-entry",
                "title": title,
                "line": None,
                "message": f"Assigned entry is missing: {title}.",
            })
        elif len(matches) > 1:
            problems.append({
                "kind": "repeated-entry",
                "title": title,
                "lines": [entry["line"] for entry in matches],
                "message": f"Assigned entry appears more than once: {title}.",
            })
        for entry in matches:
            if entry["category"] != expected_category:
                problems.append({
                    "kind": "misplaced-entry",
                    "title": title,
                    "line": entry["line"],
                    "found": entry["category"],
                    "expected": expected_category,
                    "message": f"{title} is under {entry['category']!r}; expected {expected_category!r}.",
                })
    return problems, [entry for entries in selected.values() for entry in entries]


def run_self_test() -> int:
    fixtures = Path(__file__).resolve().parent / "fixtures/r10-t024"
    cases = [
        ("valid.md", "all selected entries stay in their named categories"),
        ("misplaced.md", "a deliberately misplaced entry is reported"),
        ("repeated-heading.md", "a repeated category heading is reported"),
    ]
    failed = False
    for filename, label in cases:
        problems, entries = inspect_markdown((fixtures / filename).read_text(encoding="utf-8"))
        passed = True
        if filename == "valid.md":
            passed = not problems and len(entries) == 3 and all(isinstance(e["line"], int) for e in entries)
        if filename == "misplaced.md":
            passed = any(p["kind"] == "misplaced-entry" and p["line"] == 3 for p in problems)
        if filename == "repeated-heading.md":
            passed = any(p["kind"] == "repeated-heading" and p["lines"] == [1, 12] for p in problems)
        print(f"{'PASS' if passed else 'FAIL'} {label}")
        failed |= not passed
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run offline fixture assertions")
    parser.add_argument("--file", type=Path, default=CATALOGUE, help="French podcast catalogue file")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    try:
        text = args.file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    problems, entries = inspect_markdown(text)
    print(json.dumps({"scanned": len(entries), "entries": entries, "problems": problems}, ensure_ascii=False, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
