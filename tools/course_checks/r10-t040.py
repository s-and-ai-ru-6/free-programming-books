#!/usr/bin/env python3
"""Scoped repeatable maintenance workflow report for courses/free-courses-ko.md (R10-T040)."""

from __future__ import annotations

import argparse
import json
import platform
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET_FILE = REPO_ROOT / "courses" / "free-courses-ko.md"
DEFAULT_FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r10-t040"

SELECTED_URLS = (
    "https://www.youtube.com/playlist?list=PLRx0vPvlEmdDHxCvAQS1_6XV4deOwfVrz",
    "https://www.youtube.com/playlist?list=PLNvbgg5to7cfAx80VeQFW1Sq1mHGfiECo",
    "https://www.youtube.com/playlist?list=PL7mmuO705dG12pP82RPUR3wdD5dbYu9gZ",
)

# Recorded live observations from 2026-11-30 for the 3 fixed entries.
DEFAULT_REPO_OBSERVATIONS: dict[str, dict[str, Any]] = {
    "https://www.youtube.com/playlist?list=PLRx0vPvlEmdDHxCvAQS1_6XV4deOwfVrz": {
        "http_status": 200,
        "final_url": "https://www.youtube.com/playlist?list=PLRx0vPvlEmdDHxCvAQS1_6XV4deOwfVrz",
        "observation_date": "2026-11-30",
        "manual_decision": "keep_unchanged",
        "manual_note": "Confirmed HTTPS YouTube playlist URL, creator credited (동빈나), HTTP 200.",
    },
    "https://www.youtube.com/playlist?list=PLNvbgg5to7cfAx80VeQFW1Sq1mHGfiECo": {
        "http_status": 200,
        "final_url": "https://www.youtube.com/playlist?list=PLNvbgg5to7cfAx80VeQFW1Sq1mHGfiECo",
        "observation_date": "2026-11-30",
        "manual_decision": "keep_unchanged",
        "manual_note": "Confirmed HTTPS YouTube playlist URL, creator credited (권오흠), HTTP 200.",
    },
    "https://www.youtube.com/playlist?list=PL7mmuO705dG12pP82RPUR3wdD5dbYu9gZ": {
        "http_status": 200,
        "final_url": "https://www.youtube.com/playlist?list=PL7mmuO705dG12pP82RPUR3wdD5dbYu9gZ",
        "observation_date": "2026-11-30",
        "manual_decision": "keep_unchanged",
        "manual_note": "Confirmed HTTPS YouTube playlist URL, creator credited (프리렉), HTTP 200.",
    },
}

HEADING_RE = re.compile(r"^(#{3,4})\s+(.*)$")
ENTRY_RE = re.compile(r"^\*\s+\[([^\]]+)\]\(([^)\s]+)\)(.*)$")


@dataclass(frozen=True)
class MetadataSnapshot:
    line_number: int
    section: str
    title: str
    url: str
    creator_or_note: str


class AssertionFailure(AssertionError):
    """Raised when a self-test assertion fails."""


def parse_entries(
    markdown_path: Path,
    *,
    selected_urls: tuple[str, ...] | None = SELECTED_URLS,
) -> list[MetadataSnapshot]:
    """Parse entries with exact 1-based line numbers and section names."""
    entries: list[MetadataSnapshot] = []
    current_section = "(top)"
    for line_no, line in enumerate(markdown_path.read_text(encoding="utf-8").splitlines(), start=1):
        h_match = HEADING_RE.match(line)
        if h_match:
            current_section = re.sub(r"<[^>]+>", "", h_match.group(2)).strip()
            continue
        e_match = ENTRY_RE.match(line)
        if not e_match:
            continue
        title, url, rest = e_match.groups()
        if current_section.lower() == "index" or url.startswith("#"):
            continue
        if selected_urls is None or url in selected_urls:
            creator = rest.strip()
            if creator.startswith("- "):
                creator = creator[2:].strip()
            entries.append(
                MetadataSnapshot(
                    line_number=line_no,
                    section=current_section,
                    title=title,
                    url=url,
                    creator_or_note=creator,
                )
            )
    return entries


def build_maintenance_report(
    markdown_path: Path,
    *,
    observations: dict[str, dict[str, Any]] = DEFAULT_REPO_OBSERVATIONS,
    scoped_urls: tuple[str, ...] | None = SELECTED_URLS,
) -> dict[str, Any]:
    """Build a deterministic maintenance report separating observed facts from recommendations."""
    entries = parse_entries(markdown_path, selected_urls=scoped_urls)
    items: list[dict[str, Any]] = []

    previous_title_by_section: dict[str, str] = {}
    for entry in entries:
        obs = observations.get(entry.url, {})
        http_status = obs.get("http_status")
        error = obs.get("error")
        final_url = obs.get("final_url", entry.url)
        obs_date = obs.get("observation_date", "unobserved")

        is_https = entry.url.startswith("https://")
        is_shortened_yt = "youtu.be/" in entry.url.lower()
        lists_youtube_platform = "youtube" in entry.creator_or_note.lower()
        prev_title = previous_title_by_section.get(entry.section)
        in_alpha_order = prev_title is None or prev_title.casefold() <= entry.title.casefold()
        previous_title_by_section[entry.section] = entry.title

        observed_facts = {
            "source_line": entry.line_number,
            "section": entry.section,
            "https_scheme": is_https,
            "shortened_youtube_url": is_shortened_yt,
            "lists_youtube_as_platform": lists_youtube_platform,
            "alphabetical_with_previous": in_alpha_order,
            "http_status": http_status,
            "probe_error": error,
            "final_url": final_url,
            "observation_date": obs_date,
        }

        recommended_changes: list[str] = []
        proposed_after_url = entry.url
        proposed_after_creator = entry.creator_or_note

        if not is_https:
            recommended_changes.append("Prefer HTTPS URL if supported by host.")
        if is_shortened_yt:
            recommended_changes.append("Expand shortened youtu.be link to canonical www.youtube.com URL.")
            if final_url and "youtube.com" in final_url:
                proposed_after_url = final_url
        if lists_youtube_platform:
            recommended_changes.append("Replace generic 'YouTube' platform label with the channel/creator name per CONTRIBUTING.md.")
            proposed_after_creator = re.sub(r"\s*\(YouTube\)", "", proposed_after_creator, flags=re.I).strip()
        if not in_alpha_order:
            recommended_changes.append(f"Reorder alphabetically within '{entry.section}'.")
        if error or (http_status is not None and http_status >= 400):
            recommended_changes.append(
                "Automated check failed or timed out; retain link and verify manually before any removal."
            )

        after_metadata = MetadataSnapshot(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            url=proposed_after_url,
            creator_or_note=proposed_after_creator,
        )

        manual_decision = {
            "decision": obs.get("manual_decision", "manual_review_required" if recommended_changes else "keep_unchanged"),
            "rationale": obs.get(
                "manual_note",
                "Requires manual maintainer review." if recommended_changes else "All format and link checks pass.",
            ),
            "allow_auto_remove": False,
        }

        items.append({
            "source_line": entry.line_number,
            "before_metadata": asdict(entry),
            "observed_facts": observed_facts,
            "recommendations": recommended_changes if recommended_changes else ["no_change_needed"],
            "after_metadata": asdict(after_metadata),
            "manual_decision": manual_decision,
        })

    return {
        "task": "R10-T040",
        "target_file": str(markdown_path.relative_to(REPO_ROOT)) if markdown_path.is_relative_to(REPO_ROOT) else str(markdown_path),
        "entries_checked": len(items),
        "items": items,
    }


def _assert_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionFailure(f"{label}: expected {expected!r}, got {actual!r}")


def run_self_test(fixture_dir: Path = DEFAULT_FIXTURE_DIR, target_file: Path = DEFAULT_TARGET_FILE) -> dict[str, Any]:
    """Run deterministic offline maintenance-workflow tests."""
    observations = json.loads((fixture_dir / "observations.json").read_text(encoding="utf-8"))

    # 1. Valid fixture stability (run twice, verify byte-identical JSON)
    run_one = json.dumps(
        build_maintenance_report(fixture_dir / "valid.md", observations=observations, scoped_urls=None),
        sort_keys=True,
        ensure_ascii=False,
    )
    run_two = json.dumps(
        build_maintenance_report(fixture_dir / "valid.md", observations=observations, scoped_urls=None),
        sort_keys=True,
        ensure_ascii=False,
    )
    _assert_equal(run_one, run_two, "deterministic stable output")
    valid_data = json.loads(run_one)
    _assert_equal(valid_data["entries_checked"], 3, "valid.md entries_checked")
    for item in valid_data["items"]:
        _assert_equal(item["recommendations"], ["no_change_needed"], f"L{item['source_line']} recommendations")
        _assert_equal(item["before_metadata"], item["after_metadata"], f"L{item['source_line']} unchanged metadata")
        _assert_equal(item["manual_decision"]["allow_auto_remove"], False, "allow_auto_remove")

    # 2. Needs-attention fixture (shortened youtu.be, YouTube platform label, transient 503)
    attention = build_maintenance_report(
        fixture_dir / "needs_attention.md",
        observations=observations,
        scoped_urls=None,
    )
    _assert_equal(attention["entries_checked"], 3, "needs_attention.md entries_checked")
    item_short, item_platform, item_503 = attention["items"]
    _assert_equal(item_short["source_line"], 8, "shortened URL line")
    _assert_equal(item_short["observed_facts"]["shortened_youtube_url"], True, "shortened_youtube_url")
    _assert_equal(
        item_short["after_metadata"]["url"],
        "https://www.youtube.com/playlist?list=PLFixtureExpanded",
        "expanded after_metadata url",
    )
    _assert_equal(item_platform["source_line"], 9, "platform label line")
    _assert_equal(item_platform["observed_facts"]["lists_youtube_as_platform"], True, "lists_youtube_as_platform")
    _assert_equal(item_platform["after_metadata"]["creator_or_note"], "Example Creator", "cleaned creator")
    _assert_equal(item_503["source_line"], 10, "503 entry line")
    _assert_equal(item_503["manual_decision"]["allow_auto_remove"], False, "503 never auto-removed")

    # 3. Target repository check (courses/free-courses-ko.md lines 45-47)
    repo_report = build_maintenance_report(target_file)
    _assert_equal(repo_report["entries_checked"], 3, "repo entries_checked")
    _assert_equal([i["source_line"] for i in repo_report["items"]], [45, 46, 47], "repo source lines")
    for item in repo_report["items"]:
        _assert_equal(item["recommendations"], ["no_change_needed"], f"repo L{item['source_line']} recommendations")

    negative_caught = False
    try:
        _assert_equal([45, 46], [45, 46, 47], "synthetic failing assertion")
    except AssertionFailure:
        negative_caught = True
    _assert_equal(negative_caught, True, "failing assertion detection")

    return {
        "task": "R10-T040",
        "tool_version": f"python {platform.python_version()}",
        "status": "PASS",
        "deterministic_output_verified": run_one == run_two,
        "repo_source_lines": [i["source_line"] for i in repo_report["items"]],
        "negative_assertion_verified": negative_caught,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="R10-T040 scoped maintenance workflow report.")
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
                    f"[PASS] R10-T040 self-test: stable={report['deterministic_output_verified']}, "
                    f"repo_lines={report['repo_source_lines']}, "
                    f"negative-assertion check={report['negative_assertion_verified']}."
                )
            return 0

        report = build_maintenance_report(args.file)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(f"Maintenance pass for {report['target_file']} ({report['entries_checked']} entries):")
            for item in report["items"]:
                before = item["before_metadata"]
                facts = item["observed_facts"]
                print(
                    f"- L{item['source_line']} [{before['section']}] {before['title']} | "
                    f"HTTP={facts['http_status']} ({facts['observation_date']}) | "
                    f"decision={item['manual_decision']['decision']} | "
                    f"recommendations={', '.join(item['recommendations'])}"
                )
        return 0
    except AssertionFailure as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
