#!/usr/bin/env python3
"""Scoped access-requirement verifier for casts/free-podcasts-screencasts-de.md (R10-T039)."""

from __future__ import annotations

import argparse
import datetime
import json
import platform
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET_FILE = REPO_ROOT / "casts" / "free-podcasts-screencasts-de.md"
DEFAULT_FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r10-t039"

SELECTED_URLS = ("https://python-podcast.de/show",)

ENTRY_RE = re.compile(r"^\*\s+\[([^\]]+)\]\(([^)\s]+)\)(.*)$")
HEADING_RE = re.compile(r"^(#{3,4})\s+(.*)$")

PAYMENT_MARKERS = ("paid subscription", "members only", "subscribe to listen", "kostenpflichtig", "abo erforderlich")
AUTH_MARKERS = ("sign in to continue", "login required", "create an account", "anmeldung erforderlich", "type=\"password\"")
ENV_MARKERS = ("requires ios", "windows only", "requires spotify account", "desktop app required")
OPTIONAL_MARKERS = ("optional registration", "newsletter optional", "account requested")


@dataclass(frozen=True)
class CastEntry:
    line_number: int
    section: str
    title: str
    url: str
    existing_note: str


@dataclass(frozen=True)
class AccessAssessment:
    line_number: int
    section: str
    title: str
    cited_official_url: str
    access_label: str
    existing_note: str
    recommended_catalogue_note: str | None
    observation_date: str
    evidence_summary: str
    credentials_stored: bool
    allow_auto_remove: bool


class AssertionFailure(AssertionError):
    """Raised when a self-test assertion fails."""


def sanitize_url_no_credentials(url: str) -> str:
    """Strip any embedded userinfo from a URL so no credential is ever saved."""
    parts = urllib.parse.urlsplit(url)
    hostname = parts.hostname or ""
    if ":" in hostname and not hostname.startswith("["):
        hostname = f"[{hostname}]"
    netloc = f"{hostname}:{parts.port}" if parts.port else hostname
    return urllib.parse.urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))


def parse_entries(
    markdown_path: Path,
    *,
    selected_urls: tuple[str, ...] | None = SELECTED_URLS,
) -> list[CastEntry]:
    """Parse non-Index entries while preserving 1-based line numbers."""
    entries: list[CastEntry] = []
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
            entries.append(
                CastEntry(
                    line_number=line_no,
                    section=current_section,
                    title=title,
                    url=sanitize_url_no_credentials(url),
                    existing_note=rest.strip(),
                )
            )
    return entries


def classify_access(
    entry: CastEntry,
    observation: dict[str, Any],
    *,
    observation_date: str | None = None,
) -> AccessAssessment:
    """Classify access requirements cleanly; unavailable resources become 'unverified'."""
    obs_date = observation_date or datetime.date.today().isoformat()
    status = observation.get("status")
    error = observation.get("error")
    final_url = sanitize_url_no_credentials(observation.get("final_url") or entry.url)
    text = (observation.get("body_excerpt") or "").lower()

    if error or status is None or status >= 500 or status == 429 or status == 404:
        reason = error or f"HTTP {status}"
        return AccessAssessment(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            cited_official_url=final_url,
            access_label="unverified",
            existing_note=entry.existing_note,
            recommended_catalogue_note=None,
            observation_date=obs_date,
            evidence_summary=f"Resource unavailable during check ({reason}); labelled unverified rather than free or broken.",
            credentials_stored=False,
            allow_auto_remove=False,
        )

    if status == 402 or any(marker in text for marker in PAYMENT_MARKERS):
        return AccessAssessment(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            cited_official_url=final_url,
            access_label="payment_required",
            existing_note=entry.existing_note,
            recommended_catalogue_note="Requires payment/subscription; verify eligibility under free-access rules.",
            observation_date=obs_date,
            evidence_summary=f"Official resource {final_url} indicates payment/subscription gating.",
            credentials_stored=False,
            allow_auto_remove=False,
        )

    if status in (401, 403) or "/login" in final_url.lower() or any(marker in text for marker in AUTH_MARKERS):
        return AccessAssessment(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            cited_official_url=final_url,
            access_label="registration_required",
            existing_note=entry.existing_note,
            recommended_catalogue_note="(account *required*)",
            observation_date=obs_date,
            evidence_summary=f"Official resource {final_url} requires authentication or registration.",
            credentials_stored=False,
            allow_auto_remove=False,
        )

    if any(marker in text for marker in ENV_MARKERS):
        return AccessAssessment(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            cited_official_url=final_url,
            access_label="environment_required",
            existing_note=entry.existing_note,
            recommended_catalogue_note="(specific client environment required)",
            observation_date=obs_date,
            evidence_summary=f"Official resource {final_url} specifies an environment/client restriction.",
            credentials_stored=False,
            allow_auto_remove=False,
        )

    if any(marker in text for marker in OPTIONAL_MARKERS):
        return AccessAssessment(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            cited_official_url=final_url,
            access_label="registration_requested",
            existing_note=entry.existing_note,
            recommended_catalogue_note="(email address *requested*, not required)",
            observation_date=obs_date,
            evidence_summary=f"Official resource {final_url} requests optional registration.",
            credentials_stored=False,
            allow_auto_remove=False,
        )

    return AccessAssessment(
        line_number=entry.line_number,
        section=entry.section,
        title=entry.title,
        cited_official_url=final_url,
        access_label="free_open",
        existing_note=entry.existing_note,
        recommended_catalogue_note="No restriction note required; current catalogue entry is accurate.",
        observation_date=obs_date,
        evidence_summary=f"HTTP {status} at official resource {final_url}; public episodes accessible without login, payment, or special client.",
        credentials_stored=False,
        allow_auto_remove=False,
    )


def fetch_live_observation(url: str, timeout: float = 10.0) -> dict[str, Any]:
    """Fetch a single bounded live HTTP observation with no stored credentials."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "free-programming-books-r10-t039/1.0 (+course-check)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(65536).decode("utf-8", errors="replace")
            clean = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.I | re.S)
            clean = re.sub(r"<[^>]+>", " ", clean)
            excerpt = re.sub(r"\s+", " ", clean).strip()[:1200]
            return {
                "status": int(resp.status),
                "final_url": resp.geturl(),
                "body_excerpt": excerpt,
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        return {
            "status": int(exc.code),
            "final_url": exc.geturl(),
            "body_excerpt": "",
            "error": None,
        }
    except (TimeoutError, socket.timeout, urllib.error.URLError) as exc:
        return {
            "status": None,
            "final_url": url,
            "body_excerpt": "",
            "error": f"probe_unavailable: {exc}",
        }


def _assert_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionFailure(f"{label}: expected {expected!r}, got {actual!r}")


def run_self_test(fixture_dir: Path = DEFAULT_FIXTURE_DIR, target_file: Path = DEFAULT_TARGET_FILE) -> dict[str, Any]:
    """Run deterministic offline access-classification self-tests."""
    entries = parse_entries(fixture_dir / "entries.md", selected_urls=None)
    payload = json.loads((fixture_dir / "cases.json").read_text(encoding="utf-8"))
    obs_date = payload["observation_date"]
    cases = payload["cases"]
    _assert_equal(len(entries), len(cases), "fixture entry count")

    results = []
    for entry, case in zip(entries, cases):
        _assert_equal(entry.line_number, case["line_number"], f"{entry.title} line_number")
        assessed = classify_access(entry, case["observation"], observation_date=obs_date)
        _assert_equal(assessed.access_label, case["expected_label"], f"{entry.title} access_label")
        _assert_equal(assessed.credentials_stored, False, f"{entry.title} credentials_stored")
        _assert_equal(assessed.allow_auto_remove, False, f"{entry.title} allow_auto_remove")
        if not assessed.cited_official_url.startswith("http"):
            raise AssertionFailure(f"{entry.title} must cite official URL")
        results.append({
            "line_number": entry.line_number,
            "title": entry.title,
            "expected_label": case["expected_label"],
            "actual_label": assessed.access_label,
            "cited_official_url": assessed.cited_official_url,
            "passed": True,
        })

    # Verify credential stripping helper
    _assert_equal(
        sanitize_url_no_credentials("https://user:secret@example.org/show"),
        "https://example.org/show",
        "credential stripping",
    )

    # Verify target file scoping preserves line 8
    repo_entries = parse_entries(target_file, selected_urls=SELECTED_URLS)
    _assert_equal(len(repo_entries), 1, "repo scoped count")
    _assert_equal(repo_entries[0].line_number, 8, "repo line number")
    _assert_equal(repo_entries[0].url, "https://python-podcast.de/show", "repo URL")

    negative_caught = False
    try:
        _assert_equal("free_open", "unverified", "synthetic failing assertion")
    except AssertionFailure:
        negative_caught = True
    _assert_equal(negative_caught, True, "failing assertion detection")

    return {
        "task": "R10-T039",
        "tool_version": f"python {platform.python_version()}",
        "status": "PASS",
        "cases_passed": len(results),
        "repo_line_number": repo_entries[0].line_number,
        "negative_assertion_verified": negative_caught,
        "case_results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="R10-T039 scoped access-requirement checker.")
    parser.add_argument("--file", type=Path, default=DEFAULT_TARGET_FILE, help="Target markdown file")
    parser.add_argument("--live", action="store_true", help="Probe only the selected entry with bounded timeout")
    parser.add_argument("--timeout", type=float, default=10.0, help="Request timeout in seconds")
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
                    f"[PASS] R10-T039 self-test: {report['cases_passed']} fixture cases passed, "
                    f"repo line=L{report['repo_line_number']}, "
                    f"negative-assertion check={report['negative_assertion_verified']}."
                )
            return 0

        entries = parse_entries(args.file, selected_urls=SELECTED_URLS)
        if len(entries) != 1:
            raise AssertionFailure(f"Expected 1 scoped entry, found {len(entries)}")
        entry = entries[0]

        if args.live:
            obs = fetch_live_observation(entry.url, timeout=args.timeout)
            assessed = asdict(classify_access(entry, obs))
        else:
            # Offline cached observation from 2026-11-30 verification
            offline_obs = {
                "status": 200,
                "final_url": "https://python-podcast.de/show/",
                "body_excerpt": "Python Podcast Wir wollten über Python reden. Meistens tun wir das auch. Was ist neu in Python 3.15?",
                "error": None,
            }
            assessed = asdict(classify_access(entry, offline_obs, observation_date="2026-11-30"))

        output = {
            "task": "R10-T039",
            "target_file": str(args.file.relative_to(REPO_ROOT)) if args.file.is_relative_to(REPO_ROOT) else str(args.file),
            "live_probed": args.live,
            "assessments": [assessed],
        }
        if args.json:
            print(json.dumps(output, indent=2, ensure_ascii=False))
        else:
            print(
                f"L{assessed['line_number']} [{assessed['section']}] {assessed['title']}: "
                f"{assessed['access_label']} (cited={assessed['cited_official_url']})"
            )
        return 0
    except AssertionFailure as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
