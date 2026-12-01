#!/usr/bin/env python3
"""R10-T055: Scoped metadata verification checker for books/free-programming-books-subjects.md.

Student: Ayush Dangi (2601010088)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = REPO_ROOT / "books" / "free-programming-books-subjects.md"
DEFAULT_SECTION = "### 0 - Meta-Lists"
DEFAULT_FIXTURE = REPO_ROOT / "work" / "R10-T055" / "fixtures" / "metadata-cases.md"

SELECTED_URLS = {
    "https://www.atariarchives.org": "Atariarchives.org",
    "https://www.bento.io": "Bento",
    "http://bitsavers.trailing-edge.com": "Bitsavers.org",
}

BULLET_RE = re.compile(r"^\*\s+\[([^\]]*)\]\(([^)]*)\)(?:\s+-\s+(.+))?$")


@dataclass
class MetadataEntry:
    line_number: int
    section: str
    title: str
    url: str
    description: str | None
    valid: bool
    errors: list[str]


def validate_entry(line_number: int, section: str, title: str, url: str, description: str | None) -> MetadataEntry:
    errors: list[str] = []
    if not title.strip():
        errors.append("missing_required_title")
    parsed = urllib.parse.urlsplit(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        errors.append("missing_or_invalid_url")
    return MetadataEntry(
        line_number=line_number,
        section=section,
        title=title.strip(),
        url=url.strip(),
        description=description.strip() if description else None,
        valid=len(errors) == 0,
        errors=errors,
    )


def parse_scoped_entries(
    markdown_path: Path,
    section_heading: str = DEFAULT_SECTION,
) -> list[MetadataEntry]:
    in_section = False
    entries: list[MetadataEntry] = []

    for idx, raw_line in enumerate(markdown_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("### "):
            if stripped == section_heading:
                in_section = True
                continue
            if in_section:
                break
        if not in_section:
            continue

        match = BULLET_RE.match(stripped)
        if not match:
            continue
        title, url, desc = match.group(1), match.group(2), match.group(3)
        entries.append(validate_entry(idx, section_heading, title, url, desc))
    return entries


def run_self_test(source_path: Path, fixture_path: Path) -> int:
    source_entries = parse_scoped_entries(source_path)
    by_url = {e.url: e for e in source_entries}
    missing = set(SELECTED_URLS) - set(by_url)
    if missing:
        print(f"FAIL: Missing selected entries in {source_path}: {sorted(missing)}", file=sys.stderr)
        return 1

    for url in SELECTED_URLS:
        if not by_url[url].valid:
            print(f"FAIL: Selected entry {url} failed validation: {by_url[url].errors}", file=sys.stderr)
            return 1

    fixture_entries = parse_scoped_entries(fixture_path)
    valid_count = sum(1 for e in fixture_entries if e.valid)
    invalid_entries = [e for e in fixture_entries if not e.valid]

    checks = [
        ("fixture_valid_entries_pass", valid_count == 3),
        ("fixture_missing_title_fails", any("missing_required_title" in e.errors for e in invalid_entries)),
        ("fixture_missing_url_fails", any("missing_or_invalid_url" in e.errors for e in invalid_entries)),
    ]

    failures = 0
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            failures += 1

    print(f"Scoped entries matched: {len(SELECTED_URLS)}/{len(SELECTED_URLS)}")
    for url in SELECTED_URLS:
        e = by_url[url]
        print(f"  - L{e.line_number}: {e.title} ({e.url}) valid={e.valid}")

    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R10-T055 metadata verification checker")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture and parser assertions")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test(args.source, args.fixtures)

    entries = parse_scoped_entries(args.source)
    selected = [asdict(e) for e in entries if e.url in SELECTED_URLS]
    print(json.dumps({"source": str(args.source), "section": DEFAULT_SECTION, "selected_entries": selected}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
