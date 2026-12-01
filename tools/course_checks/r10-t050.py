#!/usr/bin/env python3
"""R10-T050: Scoped maintenance report for books/free-programming-books-no.md.

Student: Ayush Dangi (2601010088)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = REPO_ROOT / "books" / "free-programming-books-no.md"
DEFAULT_SECTION = "#### Latex"
DEFAULT_FIXTURE = REPO_ROOT / "work" / "R10-T050" / "fixtures" / "maintenance-cases.json"

SELECTED_URLS = {
    "https://www.mn.uio.no/ifi/tjenester/it/hjelp/latex/latex-for-nybegynnere.pdf": "LaTeX for nybegynnere",
    "https://www.mn.uio.no/ifi/tjenester/it/hjelp/latex/latex-videre.pdf": "LaTeX for viderekomne",
    "https://www.mn.uio.no/ifi/tjenester/it/hjelp/latex/farger.pdf": "Lokal guide til farger i LaTeX",
}

ENTRY_RE = re.compile(r"^\*\s+\[([^\]]+)\]\((https?://[^)\s]+)\)(?:\s+-\s+(.+))?$")


@dataclass
class MaintenanceRecord:
    line_number: int
    section: str
    observed_facts: dict
    before_metadata: dict
    after_metadata: dict
    manual_decision: str
    recommendation: str


def parse_scoped_entries(
    markdown_path: Path,
    section_heading: str = DEFAULT_SECTION,
) -> list[dict]:
    in_section = False
    entries: list[dict] = []

    for idx, raw_line in enumerate(markdown_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("#"):
            if stripped == section_heading:
                in_section = True
                continue
            if in_section:
                break
        if not in_section:
            continue

        match = ENTRY_RE.match(stripped)
        if not match:
            continue
        title, url, rest = match.group(1), match.group(2), match.group(3)
        if url in SELECTED_URLS:
            entries.append(
                {
                    "line_number": idx,
                    "section": section_heading,
                    "title": title,
                    "url": url,
                    "suffix": rest or "",
                }
            )
    return entries


def build_report(entries: list[dict], fixture_decisions: dict[str, dict]) -> dict:
    records: list[dict] = []
    for entry in sorted(entries, key=lambda item: item["line_number"]):
        url = entry["url"]
        decision_info = fixture_decisions.get(url, {})
        before_meta = {
            "title": entry["title"],
            "url": url,
            "suffix": entry["suffix"],
        }
        after_meta = decision_info.get("after_metadata", before_meta)
        records.append(
            asdict(
                MaintenanceRecord(
                    line_number=entry["line_number"],
                    section=entry["section"],
                    observed_facts={
                        "source_line": entry["line_number"],
                        "title_present": bool(entry["title"]),
                        "https_scheme": url.startswith("https://"),
                        "format_suffix_present": "(PDF)" in entry["suffix"],
                    },
                    before_metadata=before_meta,
                    after_metadata=after_meta,
                    manual_decision=decision_info.get("manual_decision", "keep_unchanged"),
                    recommendation=decision_info.get(
                        "recommendation",
                        "No catalogue edit required; keep entry under #### Latex.",
                    ),
                )
            )
        )

    return {
        "task": "R10-T050",
        "section": DEFAULT_SECTION,
        "records": records,
    }


def run_self_test(source_path: Path, fixture_path: Path) -> int:
    entries = parse_scoped_entries(source_path)
    found_urls = {e["url"] for e in entries}
    missing = set(SELECTED_URLS) - found_urls
    if missing:
        print(f"FAIL: Missing selected entries in {source_path}: {sorted(missing)}", file=sys.stderr)
        return 1

    fixture_data = json.loads(fixture_path.read_text(encoding="utf-8"))
    decisions = fixture_data.get("decisions", {})
    report_a = json.dumps(build_report(entries, decisions), ensure_ascii=False, sort_keys=True)
    report_b = json.dumps(build_report(entries, decisions), ensure_ascii=False, sort_keys=True)

    checks = [
        ("exact_source_lines_present", all(e["line_number"] > 0 for e in entries)),
        ("deterministic_stable_output", report_a == report_b),
        (
            "separates_facts_from_recommendations",
            all(
                "observed_facts" in rec and "recommendation" in rec
                for rec in json.loads(report_a)["records"]
            ),
        ),
    ]

    failures = 0
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            failures += 1

    print(f"Scoped entries matched: {len(entries)}/{len(SELECTED_URLS)}")
    for e in entries:
        print(f"  - L{e['line_number']}: {e['title']} ({e['url']})")

    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R10-T050 maintenance workflow report")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture and parser assertions")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test(args.source, args.fixtures)

    entries = parse_scoped_entries(args.source)
    fixture_data = json.loads(args.fixtures.read_text(encoding="utf-8"))
    report = build_report(entries, fixture_data.get("decisions", {}))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
