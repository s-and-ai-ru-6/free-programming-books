#!/usr/bin/env python3
"""Check the assigned Myanmar screencast entry using offline Markdown fixtures."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "casts/free-podcasts-screencasts-my.md"
TITLE = "Learn React Docker And Containerized In Myanmar Language"
EXPECTED_URL = "https://www.youtube.com/watch?v=Qqr8oabREA8"
EXPECTED_CATEGORY = "React"
HEADING = re.compile(r"^\s*###\s+(.+?)\s*$")
BULLET = re.compile(r"^\s*\*\s+\[(?P<title>[^\]]+)\](?P<rest>.*)$")
LINK = re.compile(r"^\((?P<url>https?://[^)\s]+)\)(?P<tail>.*)$")


def parse_selected(text: str) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    category: str | None = None
    for line_number, line in enumerate(text.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            category = heading.group(1).strip()
            continue
        bullet = BULLET.match(line)
        if not bullet or bullet.group("title").strip() != TITLE:
            continue
        rest = bullet.group("rest")
        link = LINK.match(rest)
        entries.append({
            "title": TITLE,
            "url": link.group("url") if link else "",
            "category": category or "",
            "line": line_number,
        })
    return entries


def validate(text: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    entries = parse_selected(text)
    problems: list[dict[str, object]] = []
    if not entries:
        return [{"kind": "missing-entry", "title": TITLE, "line": None}], entries
    if len(entries) > 1:
        problems.append({"kind": "duplicate-entry", "title": TITLE, "lines": [e["line"] for e in entries]})
    for entry in entries:
        if not entry["url"]:
            problems.append({"kind": "missing-url", "title": TITLE, "line": entry["line"]})
        elif entry["url"] != EXPECTED_URL:
            problems.append({
                "kind": "url-mismatch", "title": TITLE, "line": entry["line"],
                "expected": EXPECTED_URL, "actual": entry["url"],
            })
        if entry["category"] != EXPECTED_CATEGORY:
            problems.append({
                "kind": "category-mismatch", "title": TITLE, "line": entry["line"],
                "expected": EXPECTED_CATEGORY, "actual": entry["category"],
            })
    return problems, entries


def run_self_test() -> int:
    fixtures = Path(__file__).resolve().parent / "fixtures/r10-t026"
    valid = (fixtures / "valid.md").read_text(encoding="utf-8")
    malformed = (fixtures / "missing-url.md").read_text(encoding="utf-8")
    unusual = (fixtures / "unusual-url.md").read_text(encoding="utf-8")
    valid_problems, valid_rows = validate(valid)
    malformed_problems, malformed_rows = validate(malformed)
    unusual_rows = parse_selected(unusual)
    expected_unusual = "https://example.org/video%20list?watch=a+b&list=PL%2Fwith%3Fchars#chapter"
    checks = {
        "valid row in the expected category passes": not valid_problems and len(valid_rows) == 1 and valid_rows[0]["line"] == 3,
        "malformed row without a URL fails": any(p["kind"] == "missing-url" and p["line"] == 3 for p in malformed_problems) and len(malformed_rows) == 1,
        "unusual URL characters are preserved exactly": len(unusual_rows) == 1 and unusual_rows[0]["url"] == expected_unusual,
    }
    failed = False
    for label, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'} {label}")
        failed |= not passed
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run offline fixture assertions")
    parser.add_argument("--file", type=Path, default=CATALOGUE, help="Myanmar podcast/screencast list")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    try:
        text = args.file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    problems, entries = validate(text)
    print(json.dumps({"scanned": len(entries), "entries": entries, "problems": problems}, ensure_ascii=False, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
