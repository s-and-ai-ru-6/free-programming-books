#!/usr/bin/env python3
"""R10-T053: Scoped duplicate URL detector for casts/free-podcasts-screencasts-pl.md.

Student: Ayush Dangi (2601010088)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = REPO_ROOT / "casts" / "free-podcasts-screencasts-pl.md"
DEFAULT_SECTION = "### Niezależne od języka programowania"
DEFAULT_FIXTURE = REPO_ROOT / "work" / "R10-T053" / "fixtures" / "duplicates.md"

SELECTED_URLS = {
    "https://bettersoftwaredesign.pl": "Better Software Design",
    "https://www.youtube.com/playlist?list=PLYQwwHlHNdgjSEgrmGv0fbHuxd5p7f5qA": "Biznes Myśli",
    "https://www.youtube.com/playlist?list=PLdHokABybL4nu6h5C3ig4XSG2Ni6XeED0": "Chwila Dla Admina",
}

LINK_RE = re.compile(r"^\*\s+\[([^\]]+)\]\((https?://[^)\s]+)\)")


@dataclass
class Entry:
    line_number: int
    section: str
    title: str
    url: str
    normalized_url: str


def normalize_url_conservative(url: str) -> str:
    """Conservatively normalize URL while preserving query parameters and fragments."""
    parsed = urllib.parse.urlsplit(url.strip())
    scheme = parsed.scheme.lower()
    hostname = (parsed.hostname or "").lower()
    port = parsed.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None
    netloc = f"{hostname}:{port}" if port else hostname

    path = parsed.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")

    # Keep query parameters and meaningful fragments distinct.
    return urllib.parse.urlunsplit((scheme, netloc, path, parsed.query, parsed.fragment))


def parse_scoped_entries(
    markdown_path: Path,
    section_heading: str = DEFAULT_SECTION,
) -> list[Entry]:
    in_section = False
    entries: list[Entry] = []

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

        match = LINK_RE.match(stripped)
        if not match:
            continue
        title, url = match.group(1), match.group(2)
        entries.append(
            Entry(
                line_number=idx,
                section=section_heading,
                title=title,
                url=url,
                normalized_url=normalize_url_conservative(url),
            )
        )
    return entries


def find_duplicate_groups(entries: list[Entry]) -> dict[str, list[dict]]:
    exact_buckets: dict[str, list[Entry]] = defaultdict(list)
    norm_buckets: dict[str, list[Entry]] = defaultdict(list)
    for entry in entries:
        exact_buckets[entry.url].append(entry)
        norm_buckets[entry.normalized_url].append(entry)

    exact_dups = [
        {"url": url, "entries": [asdict(e) for e in group]}
        for url, group in exact_buckets.items()
        if len(group) > 1
    ]
    normalized_dups = [
        {
            "normalized_url": norm_url,
            "requires_manual_review": True,
            "entries": [asdict(e) for e in group],
        }
        for norm_url, group in norm_buckets.items()
        if len(group) > 1
    ]
    return {"exact_duplicates": exact_dups, "normalized_duplicates": normalized_dups}


def run_self_test(source_path: Path, fixture_path: Path) -> int:
    source_entries = parse_scoped_entries(source_path)
    by_url = {e.url: e for e in source_entries}
    missing = set(SELECTED_URLS) - set(by_url)
    if missing:
        print(f"FAIL: Missing selected entries in {source_path}: {sorted(missing)}", file=sys.stderr)
        return 1

    source_dups = find_duplicate_groups(source_entries)
    selected_dups = [
        g
        for g in source_dups["normalized_duplicates"]
        if any(e["url"] in SELECTED_URLS for e in g["entries"])
    ]
    if selected_dups:
        print(f"FAIL: Unexpected duplicates for selected entries: {selected_dups}", file=sys.stderr)
        return 1

    fixture_entries = parse_scoped_entries(fixture_path)
    fixture_dups = find_duplicate_groups(fixture_entries)

    exact_urls = {g["url"] for g in fixture_dups["exact_duplicates"]}
    norm_urls = {g["normalized_url"] for g in fixture_dups["normalized_duplicates"]}

    checks = [
        ("exact_duplicate_detected", "https://example.org/podcast" in exact_urls),
        ("conservative_normalization_detected", "https://bettersoftwaredesign.pl/" in norm_urls),
        (
            "query_params_kept_distinct",
            "https://www.youtube.com/playlist?list=PLYQwwHlHNdgjSEgrmGv0fbHuxd5p7f5qA" not in norm_urls
            and "https://www.youtube.com/playlist?list=PLdHokABybL4nu6h5C3ig4XSG2Ni6XeED0" not in norm_urls,
        ),
        (
            "fragments_kept_distinct",
            "https://example.org/guide#part-1" not in norm_urls
            and "https://example.org/guide#part-2" not in norm_urls,
        ),
    ]

    failures = 0
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            failures += 1

    print(f"Scoped entries matched: {len(SELECTED_URLS)}/{len(SELECTED_URLS)}")
    for url in SELECTED_URLS:
        e = by_url[url]
        print(f"  - L{e.line_number}: {e.title} ({e.url})")

    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R10-T053 duplicate URL checker")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture and parser assertions")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test(args.source, args.fixtures)

    entries = parse_scoped_entries(args.source)
    report = {
        "source": str(args.source),
        "section": DEFAULT_SECTION,
        "selected_entries": [asdict(e) for e in entries if e.url in SELECTED_URLS],
        "duplicates": find_duplicate_groups(entries),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
