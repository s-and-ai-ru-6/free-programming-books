#!/usr/bin/env python3
"""R10-T054: Category consistency checker for books/free-programming-books-langs.md.

Student: Ayush Dangi (2601010088)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = REPO_ROOT / "books" / "free-programming-books-langs.md"
DEFAULT_FIXTURE = REPO_ROOT / "work" / "R10-T054" / "fixtures" / "category-cases.md"

SELECTED_ENTRIES = {
    "https://aws.amazon.com/sap/docs/": {
        "title": "SAP AWS Technical Documentation",
        "expected_category": "ABAP",
        "subject_note": "SAP/ABAP technical documentation on AWS; valid under ABAP.",
    },
    "https://github.com/SAP/styleguides/blob/master/clean-abap/CleanABAP.md": {
        "title": "SAP Code Style Guides - Clean ABAP",
        "expected_category": "ABAP",
        "subject_note": "Official Clean ABAP style guide; valid under ABAP.",
    },
    "https://www.cs.uni.edu/~mccormic/4740/guide-c2ada.pdf": {
        "title": "A Guide to Ada for C and C++ Programmers",
        "expected_category": "Ada",
        "subject_note": "Teaches Ada to C/C++ programmers; valid under Ada (do not reclassify from 'C and C++' keywords).",
    },
}

HEADING_RE = re.compile(r"^(#{2,4})\s+(.+?)\s*$")
LINK_RE = re.compile(r"^\*\s+\[([^\]]+)\]\((https?://[^)\s]+)\)(.*)$")
SUBJECT_HINT_RE = re.compile(r"<!--\s*subject:([A-Za-z0-9_+.-]+)\s*-->")


@dataclass
class CategoryEntry:
    line_number: int
    category: str
    title: str
    url: str
    declared_subject: str | None = None


def analyze_categories(
    markdown_path: Path,
    allowed_categories: set[str] | None = None,
) -> dict:
    heading_lines: dict[str, list[int]] = defaultdict(list)
    entries: list[CategoryEntry] = []
    misplaced: list[dict] = []
    current_category = ""

    for idx, raw_line in enumerate(markdown_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        h_match = HEADING_RE.match(stripped)
        if h_match and len(h_match.group(1)) == 3:
            current_category = h_match.group(2)
            heading_lines[current_category].append(idx)
            continue

        if allowed_categories and current_category not in allowed_categories:
            continue

        l_match = LINK_RE.match(stripped)
        if not l_match:
            continue

        title, url, rest = l_match.group(1), l_match.group(2), l_match.group(3)
        subj_match = SUBJECT_HINT_RE.search(rest)
        declared_subject = subj_match.group(1) if subj_match else None

        entry = CategoryEntry(
            line_number=idx,
            category=current_category,
            title=title,
            url=url,
            declared_subject=declared_subject,
        )
        entries.append(entry)

        if declared_subject and declared_subject != current_category:
            misplaced.append(
                {
                    "line_number": idx,
                    "title": title,
                    "url": url,
                    "current_category": current_category,
                    "actual_subject": declared_subject,
                    "reason": f"Resource subject is {declared_subject}, currently placed under {current_category}.",
                }
            )
        elif url in SELECTED_ENTRIES:
            expected = SELECTED_ENTRIES[url]["expected_category"]
            if current_category != expected:
                misplaced.append(
                    {
                        "line_number": idx,
                        "title": title,
                        "url": url,
                        "current_category": current_category,
                        "actual_subject": expected,
                        "reason": SELECTED_ENTRIES[url]["subject_note"],
                    }
                )

    repeated_headings = [
        {"heading": h, "lines": lines}
        for h, lines in heading_lines.items()
        if len(lines) > 1
    ]

    return {
        "entries": [asdict(e) for e in entries],
        "misplaced": misplaced,
        "repeated_headings": repeated_headings,
    }


def run_self_test(source_path: Path, fixture_path: Path) -> int:
    source_report = analyze_categories(source_path, allowed_categories={"ABAP", "Ada"})
    by_url = {e["url"]: e for e in source_report["entries"]}
    missing = set(SELECTED_ENTRIES) - set(by_url)
    if missing:
        print(f"FAIL: Missing selected entries in {source_path}: {sorted(missing)}", file=sys.stderr)
        return 1

    if source_report["misplaced"]:
        print(f"FAIL: Unexpected misplaced selected entries in source: {source_report['misplaced']}", file=sys.stderr)
        return 1

    fixture_report = analyze_categories(fixture_path)
    misplaced_urls = {m["url"] for m in fixture_report["misplaced"]}
    repeated = {r["heading"] for r in fixture_report["repeated_headings"]}

    checks = [
        ("valid_categories_preserved", "https://www.cs.uni.edu/~mccormic/4740/guide-c2ada.pdf" not in misplaced_urls),
        ("deliberate_misplaced_detected", "https://example.org/python-book.pdf" in misplaced_urls),
        ("repeated_heading_detected", "ABAP" in repeated),
    ]

    failures = 0
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            failures += 1

    print(f"Scoped entries matched: {len(SELECTED_ENTRIES)}/{len(SELECTED_ENTRIES)}")
    for url in SELECTED_ENTRIES:
        e = by_url[url]
        print(f"  - L{e['line_number']} [{e['category']}]: {e['title']} ({e['url']})")

    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R10-T054 category consistency checker")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture and parser assertions")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test(args.source, args.fixtures)

    report = analyze_categories(args.source, allowed_categories={"ABAP", "Ada"})
    report["selected_entries"] = [e for e in report["entries"] if e["url"] in SELECTED_ENTRIES]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
