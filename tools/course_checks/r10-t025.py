#!/usr/bin/env python3
"""Validate stored metadata for three assigned Marathi course entries."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "courses/free-courses-mr.md"
EXPECTED = {
    "अँड्रॉइड ऍप डेव्हलपमेंट मराठी | Android App Development in Marathi": {
        "category": "Android",
        "url": "https://youtube.com/playlist?list=PLy1NOWTMDFjDLCgmxRNLDJtlutJOYl2d7",
    },
    "Angular in Marathi": {
        "category": "Angular",
        "url": "https://youtube.com/playlist?list=PLpDAynbYcV3sruD9MNfmZtimPCKHicA2V",
    },
    "Angular Tutorials in Marathi": {
        "category": "Angular",
        "url": "https://youtube.com/playlist?list=PLMs908ICeVMEBw4CevNdPvvIJDaQV1ISN",
    },
}
HEADING = re.compile(r"^\s*###\s+(.+?)\s*$")
BULLET = re.compile(r"^\s*\*\s+\[(?P<title>[^\]]+)\](?P<rest>.*)$")
LINK = re.compile(r"^\((?P<url>[^)\s]*)\)(?P<tail>.*)$")
ATTRIBUTION = re.compile(r"^\s*-\s*(?P<provider>.+?)(?:\s+\([^)]*\))?\s*$")


def parse_entries(text: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    category: str | None = None
    for line_number, line in enumerate(text.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            category = heading.group(1).strip()
            continue
        bullet = BULLET.match(line)
        if not bullet:
            continue
        title = bullet.group("title").replace(r"\|", "|").strip()
        if title not in EXPECTED:
            continue
        rest = bullet.group("rest")
        link = LINK.match(rest)
        url = link.group("url") if link else ""
        tail = link.group("tail") if link else rest
        attribution = ATTRIBUTION.match(tail)
        rows.append({
            "title": title,
            "url": url,
            "provider": attribution.group("provider").strip() if attribution else "",
            "category": category or "",
            "line": line_number,
        })
    return rows


def validate(text: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    rows = parse_entries(text)
    by_title: dict[str, list[dict[str, object]]] = {title: [] for title in EXPECTED}
    for row in rows:
        by_title[str(row["title"])].append(row)
    problems: list[dict[str, object]] = []
    for title, expected in EXPECTED.items():
        matches = by_title[title]
        if not matches:
            problems.append({"kind": "missing-entry", "title": title, "line": None})
            continue
        if len(matches) > 1:
            problems.append({"kind": "duplicate-entry", "title": title, "lines": [r["line"] for r in matches]})
        for row in matches:
            for field in ("url", "provider", "category"):
                value = row[field]
                if not value:
                    problems.append({"kind": "missing-field", "field": field, "title": title, "line": row["line"]})
            if row["url"] and row["url"] != expected["url"]:
                problems.append({
                    "kind": "url-mismatch", "title": title, "line": row["line"],
                    "expected": expected["url"], "actual": row["url"],
                })
            if row["category"] and row["category"] != expected["category"]:
                problems.append({
                    "kind": "category-mismatch", "title": title, "line": row["line"],
                    "expected": expected["category"], "actual": row["category"],
                })
    return problems, rows


def run_self_test() -> int:
    fixtures = Path(__file__).resolve().parent / "fixtures/r10-t025"
    cases = [
        ("valid.md", "all expected title, URL, attribution, and category fields are present"),
        ("missing-provider.md", "a missing provider attribution fails"),
        ("missing-url.md", "a missing playlist URL fails"),
    ]
    failed = False
    for filename, label in cases:
        problems, rows = validate((fixtures / filename).read_text(encoding="utf-8"))
        if filename == "valid.md":
            passed = not problems and len(rows) == 3 and [r["line"] for r in rows] == [3, 7, 8]
        else:
            field = "provider" if filename == "missing-provider.md" else "url"
            passed = any(p["kind"] == "missing-field" and p["field"] == field for p in problems)
        print(f"{'PASS' if passed else 'FAIL'} {label}")
        failed |= not passed
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run offline fixture assertions")
    parser.add_argument("--file", type=Path, default=CATALOGUE, help="Marathi courses Markdown file")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    try:
        text = args.file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    problems, rows = validate(text)
    print(json.dumps({"scanned": len(rows), "entries": rows, "problems": problems}, ensure_ascii=False, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
