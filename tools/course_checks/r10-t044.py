#!/usr/bin/env python3
"""Scoped category consistency checker for more/free-programming-playgrounds.md (R10-T044)."""

from __future__ import annotations

import argparse
import json
import platform
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET_FILE = REPO_ROOT / "more" / "free-programming-playgrounds.md"
DEFAULT_FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r10-t044"

SELECTED_URLS = (
    "https://www.cs.usfca.edu/~galles/visualization/Algorithms.html",
    "https://algorithm-visualizer.org",
    "https://visualgo.net/en",
)

# Evidence-backed subject classifications (never inferred solely from title keywords).
REPO_SUBJECT_EVIDENCE: dict[str, dict[str, Any]] = {
    "https://www.cs.usfca.edu/~galles/visualization/Algorithms.html": {
        "actual_subject": "Interactive animations for classic data structures and algorithms (David Galles, USF).",
        "verified_category": "Algorithms",
        "live_probe_note": (
            "Observed 2026-11-30: automated TLS check reported CERTIFICATE_VERIFY_FAILED (self-signed chain); "
            "retained unchanged per policy (do not remove on a single automated failure)."
        ),
    },
    "https://algorithm-visualizer.org": {
        "actual_subject": "Interactive online platform that visualizes algorithms from code (Algorithm Visualizer).",
        "verified_category": "Algorithms",
        "live_probe_note": "Observed 2026-11-30: HTTP 200 ('Algorithm Visualizer').",
    },
    "https://visualgo.net/en": {
        "actual_subject": "Interactive animations for visualising data structures and algorithms (VisuAlgo).",
        "verified_category": "Algorithms",
        "live_probe_note": (
            "Observed 2026-11-30: automated TLS handshake timed out; "
            "retained unchanged per policy (do not remove on a single automated failure)."
        ),
    },
}

HEADING_RE = re.compile(r"^(#{3,4})\s+(.*)$")
ENTRY_RE = re.compile(r"^\*\s+\[([^\]]+)\]\(([^)\s]+)\)(.*)$")


@dataclass(frozen=True)
class HeadingInfo:
    line_number: int
    level: int
    name: str
    parent_h3: str | None


@dataclass(frozen=True)
class ScopedMapping:
    line_number: int
    title: str
    url: str
    assigned_category: str
    verified_category: str | None
    actual_subject: str | None
    placement_status: str
    proposed_move: str | None
    keyword_only_reclassified: bool
    allow_auto_remove: bool


class AssertionFailure(AssertionError):
    """Raised when a self-test assertion fails."""


def _clean_heading(raw: str) -> str:
    return re.sub(r"<[^>]+>", "", raw).strip()


def analyze_categories(
    markdown_path: Path,
    *,
    subject_evidence: dict[str, dict[str, Any]] = REPO_SUBJECT_EVIDENCE,
    scoped_urls: tuple[str, ...] | None = SELECTED_URLS,
) -> dict[str, Any]:
    """Analyze headings and category placement while preserving source line numbers."""
    lines = markdown_path.read_text(encoding="utf-8").splitlines()
    headings: list[HeadingInfo] = []
    index_links: list[tuple[int, str, str]] = []
    repeated_headings: list[dict[str, Any]] = []
    mappings: list[ScopedMapping] = []
    misplaced_entries: list[dict[str, Any]] = []

    current_h3: str | None = None
    current_section: str = "(top)"
    seen_h3: dict[str, list[int]] = defaultdict(list)
    seen_h4_under_h3: dict[tuple[str, str], list[int]] = defaultdict(list)

    for line_no, line in enumerate(lines, start=1):
        h_match = HEADING_RE.match(line)
        if h_match:
            level = len(h_match.group(1))
            name = _clean_heading(h_match.group(2))
            if level == 3:
                current_h3 = name
                current_section = name
                if name.lower() != "index":
                    seen_h3[name.lower()].append(line_no)
                headings.append(HeadingInfo(line_number=line_no, level=3, name=name, parent_h3=None))
            else:
                current_section = name
                seen_h4_under_h3[(current_h3 or "(root)", name.lower())].append(line_no)
                headings.append(HeadingInfo(line_number=line_no, level=4, name=name, parent_h3=current_h3))
            continue

        e_match = ENTRY_RE.match(line)
        if not e_match:
            continue
        title, url, _ = e_match.groups()
        if current_section.lower() == "index" or url.startswith("#"):
            index_links.append((line_no, title, url))
            continue

        if scoped_urls is not None and url not in scoped_urls:
            continue

        evidence = subject_evidence.get(url)
        verified_cat = evidence["verified_category"] if evidence else None
        actual_subject = evidence["actual_subject"] if evidence else None
        assigned_cat = current_h3 if current_h3 else current_section

        if verified_cat is None:
            status = "unverified_subject"
            proposed_move = None
        elif verified_cat == assigned_cat or verified_cat == current_section:
            status = "valid_placement"
            proposed_move = None
        else:
            status = "misplaced_entry"
            proposed_move = (
                f"Move L{line_no} ({title}) from '{assigned_cat}' to '{verified_cat}' "
                f"(subject evidence: {actual_subject})"
            )
            misplaced_entries.append({
                "line_number": line_no,
                "title": title,
                "url": url,
                "current_category": assigned_cat,
                "recommended_category": verified_cat,
                "actual_subject": actual_subject,
                "keyword_only_reclassified": False,
            })

        mappings.append(
            ScopedMapping(
                line_number=line_no,
                title=title,
                url=url,
                assigned_category=assigned_cat or "(none)",
                verified_category=verified_cat,
                actual_subject=actual_subject,
                placement_status=status,
                proposed_move=proposed_move,
                keyword_only_reclassified=False,
                allow_auto_remove=False,
            )
        )

    for h3_key, line_nums in seen_h3.items():
        if len(line_nums) > 1:
            repeated_headings.append({
                "level": 3,
                "heading": h3_key,
                "line_numbers": line_nums,
            })
    for (parent_h3, h4_key), line_nums in seen_h4_under_h3.items():
        if len(line_nums) > 1:
            repeated_headings.append({
                "level": 4,
                "parent": parent_h3,
                "heading": h4_key,
                "line_numbers": line_nums,
            })

    return {
        "total_headings": len(headings),
        "index_entries": len(index_links),
        "repeated_headings": repeated_headings,
        "misplaced_entries": misplaced_entries,
        "scoped_mappings": [asdict(m) for m in mappings],
    }


def _assert_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionFailure(f"{label}: expected {expected!r}, got {actual!r}")


def run_self_test(fixture_dir: Path = DEFAULT_FIXTURE_DIR, target_file: Path = DEFAULT_TARGET_FILE) -> dict[str, Any]:
    """Run deterministic offline category-consistency tests."""
    subjects = json.loads((fixture_dir / "subjects.json").read_text(encoding="utf-8"))

    # 1. Valid fixture (including keyword-trap title 'Visualizing Algorithms in JavaScript' under Algorithms)
    valid_report = analyze_categories(
        fixture_dir / "valid.md",
        subject_evidence=subjects,
        scoped_urls=None,
    )
    _assert_equal(valid_report["repeated_headings"], [], "valid.md repeated_headings")
    _assert_equal(valid_report["misplaced_entries"], [], "valid.md misplaced_entries")
    _assert_equal(len(valid_report["scoped_mappings"]), 4, "valid.md scoped_mappings count")
    for item in valid_report["scoped_mappings"]:
        _assert_equal(item["placement_status"], "valid_placement", f"valid.md {item['title']}")
        _assert_equal(item["keyword_only_reclassified"], False, "keyword_only_reclassified")

    # 2. Misplaced fixture (SQL playground placed inside ### Algorithms)
    misplaced_report = analyze_categories(
        fixture_dir / "misplaced.md",
        subject_evidence=subjects,
        scoped_urls=None,
    )
    _assert_equal(len(misplaced_report["misplaced_entries"]), 1, "misplaced.md misplaced_entries count")
    misplaced = misplaced_report["misplaced_entries"][0]
    _assert_equal(misplaced["line_number"], 12, "misplaced entry line_number")
    _assert_equal(misplaced["current_category"], "Algorithms", "misplaced current_category")
    _assert_equal(misplaced["recommended_category"], "SQL", "misplaced recommended_category")
    if not misplaced["actual_subject"]:
        raise AssertionFailure("misplaced entry must cite resource's actual subject")

    # 3. Repeated heading fixture
    repeated_report = analyze_categories(
        fixture_dir / "repeated-heading.md",
        subject_evidence=subjects,
        scoped_urls=None,
    )
    _assert_equal(len(repeated_report["repeated_headings"]), 1, "repeated-heading.md count")
    _assert_equal(repeated_report["repeated_headings"][0]["line_numbers"], [6, 12], "repeated heading lines")

    # 4. Target repository check (more/free-programming-playgrounds.md)
    repo_report = analyze_categories(
        target_file,
        subject_evidence=REPO_SUBJECT_EVIDENCE,
        scoped_urls=SELECTED_URLS,
    )
    _assert_equal(repo_report["repeated_headings"], [], "repo repeated_headings")
    _assert_equal(repo_report["misplaced_entries"], [], "repo misplaced_entries")
    _assert_equal(
        [(m["line_number"], m["assigned_category"]) for m in repo_report["scoped_mappings"]],
        [(61, "Algorithms"), (62, "Algorithms"), (63, "Algorithms")],
        "repo scoped line numbers and categories",
    )

    negative_caught = False
    try:
        _assert_equal("SQL", "Algorithms", "synthetic failing assertion")
    except AssertionFailure:
        negative_caught = True
    _assert_equal(negative_caught, True, "failing assertion detection")

    return {
        "task": "R10-T044",
        "tool_version": f"python {platform.python_version()}",
        "status": "PASS",
        "valid_entries_verified": len(valid_report["scoped_mappings"]),
        "misplaced_detected_line": misplaced["line_number"],
        "repeated_heading_lines": repeated_report["repeated_headings"][0]["line_numbers"],
        "repo_scoped_lines": [m["line_number"] for m in repo_report["scoped_mappings"]],
        "negative_assertion_verified": negative_caught,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="R10-T044 scoped category consistency checker.")
    parser.add_argument("--file", type=Path, default=DEFAULT_TARGET_FILE, help="Target markdown file")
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
                    f"[PASS] R10-T044 self-test: valid={report['valid_entries_verified']}, "
                    f"misplaced=L{report['misplaced_detected_line']}, "
                    f"repeated_lines={report['repeated_heading_lines']}, "
                    f"repo_lines={report['repo_scoped_lines']}, "
                    f"negative-assertion check={report['negative_assertion_verified']}."
                )
            return 0

        report = analyze_categories(args.file)
        output = {
            "task": "R10-T044",
            "target_file": str(args.file.relative_to(REPO_ROOT)) if args.file.is_relative_to(REPO_ROOT) else str(args.file),
            **report,
        }
        if args.json:
            print(json.dumps(output, indent=2, ensure_ascii=False))
        else:
            for item in output["scoped_mappings"]:
                print(
                    f"L{item['line_number']} [{item['assigned_category']}] "
                    f"{item['title']} -> {item['placement_status']}"
                )
            print(
                f"Repeated headings: {len(output['repeated_headings'])}, "
                f"Misplaced entries: {len(output['misplaced_entries'])}"
            )
        return 0
    except AssertionFailure as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
