#!/usr/bin/env python3
"""Scoped duplicate URL detector for more/problem-sets-competitive-programming.md (R10-T043)."""

from __future__ import annotations

import argparse
import json
import platform
import re
import sys
import urllib.parse
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET_FILE = REPO_ROOT / "more" / "problem-sets-competitive-programming.md"
DEFAULT_FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r10-t043"

SELECTED_URLS = (
    "https://github.com/E869120/Competitive-Programming/blob/master/%5BTutorial%5D%20A%20Way%20to%20Practice%20Competitive%20Programming.pdf",
    "https://a2oj.netlify.app",
    "https://cp-algorithms.com",
)

ENTRY_RE = re.compile(r"^\*\s+\[([^\]]+)\]\(([^)\s]+)\)(.*)$")
HEADING_RE = re.compile(r"^(#{3,4})\s+(.*)$")


@dataclass(frozen=True)
class ResourceEntry:
    line_number: int
    section: str
    title: str
    url: str
    normalized_url: str


class AssertionFailure(AssertionError):
    """Raised when a self-test assertion fails."""


def conservative_normalize_url(url: str) -> str:
    """Conservatively normalize a URL while keeping query parameters and fragments distinct.

    Normalizations applied:
    - Lowercase scheme and hostname.
    - Strip default ports (:80 for http, :443 for https).
    - Strip trailing slash ONLY when path is just '/' (root domain).
    - Preserve path case, query parameters, and non-empty fragments verbatim.
    """
    parts = urllib.parse.urlsplit(url.strip())
    scheme = parts.scheme.lower()
    hostname = (parts.hostname or "").lower()
    port = parts.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None

    netloc = hostname
    if ":" in hostname and not hostname.startswith("["):
        netloc = f"[{hostname}]"
    if port is not None:
        netloc = f"{netloc}:{port}"
    if parts.username:
        auth = parts.username
        if parts.password:
            auth = f"{auth}:{parts.password}"
        netloc = f"{auth}@{netloc}"

    path = parts.path
    if path == "/":
        path = ""

    # Preserve query and meaningful fragments exactly so distinct anchors/queries never merge.
    query = parts.query
    fragment = parts.fragment

    return urllib.parse.urlunsplit((scheme, netloc, path, query, fragment))


def parse_entries(markdown_path: Path) -> list[ResourceEntry]:
    """Parse non-Index markdown entries with 1-based line numbers and section context."""
    entries: list[ResourceEntry] = []
    current_section = "(top)"
    for line_no, line in enumerate(markdown_path.read_text(encoding="utf-8").splitlines(), start=1):
        heading_match = HEADING_RE.match(line)
        if heading_match:
            current_section = re.sub(r"<[^>]+>", "", heading_match.group(2)).strip()
            continue
        entry_match = ENTRY_RE.match(line)
        if not entry_match:
            continue
        title, url, _ = entry_match.groups()
        if current_section.lower() == "index" or url.startswith("#"):
            continue
        entries.append(
            ResourceEntry(
                line_number=line_no,
                section=current_section,
                title=title,
                url=url,
                normalized_url=conservative_normalize_url(url),
            )
        )
    return entries


def detect_duplicates(
    entries: list[ResourceEntry],
    *,
    scoped_urls: tuple[str, ...] | None = SELECTED_URLS,
    manual_reviews: dict[tuple[int, int], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Group exact and conservative-normalized duplicate URLs without auto-merging."""
    manual_reviews = manual_reviews or {}
    scoped_normalized = {conservative_normalize_url(u) for u in scoped_urls} if scoped_urls else None

    exact_buckets: dict[str, list[ResourceEntry]] = defaultdict(list)
    norm_buckets: dict[str, list[ResourceEntry]] = defaultdict(list)

    for entry in entries:
        exact_buckets[entry.url].append(entry)
        norm_buckets[entry.normalized_url].append(entry)

    exact_groups: list[dict[str, Any]] = []
    conservative_groups: list[dict[str, Any]] = []
    proposed_deletions: list[dict[str, Any]] = []

    for norm_url, group in norm_buckets.items():
        if len(group) < 2:
            continue
        if scoped_normalized is not None and norm_url not in scoped_normalized:
            continue
        raw_urls = {item.url for item in group}
        match_kind = "exact_duplicate" if len(raw_urls) == 1 else "conservative_normalized_match"
        serialized_entries = [asdict(item) for item in group]
        record = {
            "match_kind": match_kind,
            "normalized_url": norm_url,
            "count": len(group),
            "auto_merge": False,
            "entries": serialized_entries,
        }
        if match_kind == "exact_duplicate":
            exact_groups.append(record)
        else:
            conservative_groups.append(record)

        # Require an explicit manually reviewed pair for every proposed deletion.
        for idx in range(1, len(group)):
            first = group[0]
            dup = group[idx]
            pair_key = (min(first.line_number, dup.line_number), max(first.line_number, dup.line_number))
            review = manual_reviews.get(pair_key)
            if review:
                proposed_deletions.append({
                    "normalized_url": norm_url,
                    "manually_reviewed_pair": [first.line_number, dup.line_number],
                    "keep_line": review["keep_line"],
                    "proposed_delete_line": review["proposed_delete_line"],
                    "rationale": review["rationale"],
                    "auto_delete": False,
                })
            else:
                proposed_deletions.append({
                    "normalized_url": norm_url,
                    "manually_reviewed_pair": [first.line_number, dup.line_number],
                    "keep_line": None,
                    "proposed_delete_line": None,
                    "rationale": "Manual review required before proposing deletion.",
                    "auto_delete": False,
                })

    scoped_entries = [
        asdict(e)
        for e in entries
        if scoped_normalized is None or e.normalized_url in scoped_normalized
    ]

    return {
        "total_entries_scanned": len(entries),
        "scoped_entries": scoped_entries,
        "exact_duplicate_groups": exact_groups,
        "conservative_normalized_groups": conservative_groups,
        "proposed_deletions": proposed_deletions,
    }


DEFAULT_MANUAL_REVIEWS = {
    (14, 100): {
        "keep_line": 100,
        "proposed_delete_line": 14,
        "rationale": (
            "Observed 2026-11-30: https://a2oj.netlify.app resolves (HTTP 200) to 'Static A2OJ' "
            "hosting static A2OJ Ladders. Line 100 under '### Ladders' is the accurate category; "
            "Line 14 under '### Competitive Programming' is an exact duplicate candidate pending maintainer confirmation."
        ),
    }
}


def _assert_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionFailure(f"{label}: expected {expected!r}, got {actual!r}")


def run_self_test(fixture_dir: Path = DEFAULT_FIXTURE_DIR, target_file: Path = DEFAULT_TARGET_FILE) -> dict[str, Any]:
    """Run deterministic offline duplicate-detection tests."""
    entries_path = fixture_dir / "entries.md"
    expected_path = fixture_dir / "expected.json"
    expected = json.loads(expected_path.read_text(encoding="utf-8"))

    fixture_entries = parse_entries(entries_path)
    fixture_report = detect_duplicates(fixture_entries, scoped_urls=None)

    actual_exact_urls = sorted(g["normalized_url"] for g in fixture_report["exact_duplicate_groups"])
    actual_cons_urls = sorted(g["normalized_url"] for g in fixture_report["conservative_normalized_groups"])
    _assert_equal(actual_exact_urls, sorted(expected["exact_duplicate_urls"]), "exact_duplicate_urls")
    _assert_equal(actual_cons_urls, sorted(expected["conservative_normalized_urls"]), "conservative_normalized_urls")

    # Verify query parameters and fragments stay distinct (must NOT be grouped)
    grouped_urls = set(actual_exact_urls) | set(actual_cons_urls)
    for distinct_url in expected["must_remain_distinct_urls"]:
        norm = conservative_normalize_url(distinct_url)
        if norm in grouped_urls:
            raise AssertionFailure(f"Distinct URL {distinct_url} was incorrectly merged under {norm}")

    # Verify every proposed deletion references a manually reviewed pair and never auto-deletes
    for deletion in fixture_report["proposed_deletions"]:
        _assert_equal(len(deletion["manually_reviewed_pair"]), 2, "manually_reviewed_pair length")
        _assert_equal(deletion["auto_delete"], False, "auto_delete must be False")

    # Verify target repository scoping preserves lines 13, 14, 15 and detects L14 <-> L100 exact duplicate
    repo_entries = parse_entries(target_file)
    repo_report = detect_duplicates(repo_entries, scoped_urls=SELECTED_URLS, manual_reviews=DEFAULT_MANUAL_REVIEWS)
    scoped_lines = [e["line_number"] for e in repo_report["scoped_entries"]]
    _assert_equal(sorted(scoped_lines), [13, 14, 15, 100], "repo scoped entry + duplicate line numbers")
    _assert_equal(len(repo_report["exact_duplicate_groups"]), 1, "repo exact duplicate group count")
    _assert_equal(
        [e["line_number"] for e in repo_report["exact_duplicate_groups"][0]["entries"]],
        [14, 100],
        "repo exact duplicate pair lines",
    )
    _assert_equal(
        repo_report["proposed_deletions"][0]["manually_reviewed_pair"],
        [14, 100],
        "repo manually reviewed pair",
    )

    negative_caught = False
    try:
        _assert_equal("https://example.org/a?q=1", "https://example.org/a?q=2", "synthetic failing assertion")
    except AssertionFailure:
        negative_caught = True
    _assert_equal(negative_caught, True, "failing assertion detection")

    return {
        "task": "R10-T043",
        "tool_version": f"python {platform.python_version()}",
        "status": "PASS",
        "fixture_exact_groups": actual_exact_urls,
        "fixture_conservative_groups": actual_cons_urls,
        "distinct_urls_verified": len(expected["must_remain_distinct_urls"]),
        "repo_duplicate_pair": [14, 100],
        "negative_assertion_verified": negative_caught,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="R10-T043 scoped duplicate URL checker.")
    parser.add_argument("--file", type=Path, default=DEFAULT_TARGET_FILE, help="Target markdown file")
    parser.add_argument("--all-file", action="store_true", help="Report duplicates across entire file")
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture self-tests")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    try:
        if args.self_test:
            report = run_self_test(target_file=args.file)
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                print(
                    f"[PASS] R10-T043 self-test: exact={len(report['fixture_exact_groups'])}, "
                    f"conservative={len(report['fixture_conservative_groups'])}, "
                    f"distinct={report['distinct_urls_verified']}, "
                    f"repo_pair={report['repo_duplicate_pair']}, "
                    f"negative-assertion check={report['negative_assertion_verified']}."
                )
            return 0

        entries = parse_entries(args.file)
        scoped = None if args.all_file else SELECTED_URLS
        report = detect_duplicates(entries, scoped_urls=scoped, manual_reviews=DEFAULT_MANUAL_REVIEWS)
        output = {
            "task": "R10-T043",
            "target_file": str(args.file.relative_to(REPO_ROOT)) if args.file.is_relative_to(REPO_ROOT) else str(args.file),
            **report,
        }
        if args.json:
            print(json.dumps(output, indent=2, ensure_ascii=False))
        else:
            print(f"Scanned {output['total_entries_scanned']} entries in {output['target_file']}")
            for g in output["exact_duplicate_groups"] + output["conservative_normalized_groups"]:
                lines = ", ".join(f"L{e['line_number']} ({e['section']})" for e in g["entries"])
                print(f"[{g['match_kind']}] {g['normalized_url']} -> {lines}")
        return 0
    except AssertionFailure as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
