#!/usr/bin/env python3
"""Scoped redirect-chain verification tool for courses/free-courses-fi.md (R10-T042)."""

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
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET_FILE = REPO_ROOT / "courses" / "free-courses-fi.md"
DEFAULT_FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r10-t042"

SELECTED_URLS = (
    "https://tim.jyu.fi/view/kurssit/tie/ohj1/moniste/Ohjelmointi-1",
    "https://www.elementsofai.com/fi/",
    "https://koodiaapinen.fi",
)

ENTRY_RE = re.compile(r"^\*\s+\[([^\]]+)\]\(([^)\s]+)\)(.*)$")
HEADING_RE = re.compile(r"^(#{3,4})\s+(.*)$")
LOGIN_PATH_HINTS = ("/login", "/signin", "/sign-in", "/auth", "/sso", "accounts.google.com")
LOGIN_BODY_HINTS = ("type=\"password\"", "name=\"password\"", "sign in to continue", "kirjaudu")
REDIRECT_STATUSES = {301, 302, 303, 307, 308}
PERMANENT_REDIRECTS = {301, 308}
TRANSIENT_STATUSES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class CourseEntry:
    line_number: int
    section: str
    title: str
    url: str
    raw_line: str


@dataclass
class HopRecord:
    hop: int
    status: int | None
    from_url: str
    location: str | None


@dataclass
class RedirectResult:
    line_number: int
    section: str
    title: str
    original_url: str
    classification: str
    recommended_action: str
    final_official_url: str | None
    observation_date: str
    requests_used: int
    budget_limit: int
    allow_auto_remove: bool
    hops: list[HopRecord]
    detail: str


class AssertionFailure(AssertionError):
    """Raised when a self-test assertion fails."""


def parse_markdown_entries(
    markdown_path: Path,
    selected_urls: tuple[str, ...] | None = SELECTED_URLS,
) -> list[CourseEntry]:
    """Parse entries from a markdown list while preserving 1-based line numbers."""
    entries: list[CourseEntry] = []
    current_section = "(top)"
    lines = markdown_path.read_text(encoding="utf-8").splitlines()
    for line_no, line in enumerate(lines, start=1):
        heading_match = HEADING_RE.match(line)
        if heading_match:
            heading_text = re.sub(r"<[^>]+>", "", heading_match.group(2)).strip()
            current_section = heading_text
            continue
        entry_match = ENTRY_RE.match(line)
        if not entry_match:
            continue
        title, url, _ = entry_match.groups()
        if current_section.lower() == "index" or url.startswith("#"):
            continue
        if selected_urls is None or url in selected_urls:
            entries.append(
                CourseEntry(
                    line_number=line_no,
                    section=current_section,
                    title=title,
                    url=url,
                    raw_line=line,
                )
            )
    return entries


def _looks_like_login_wall(url: str, status: int | None, body_snippet: str = "") -> bool:
    if status in (401, 403):
        return True
    lowered_url = url.lower()
    if any(hint in lowered_url for hint in LOGIN_PATH_HINTS):
        return True
    lowered_body = body_snippet.lower()
    return any(hint in lowered_body for hint in LOGIN_BODY_HINTS)


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def live_transport(url: str, timeout: float) -> dict[str, Any]:
    """Perform a single non-redirecting HTTP GET request with strict timeout."""
    opener = urllib.request.build_opener(_NoRedirectHandler())
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "User-Agent": "free-programming-books-r10-t042/1.0 (+course-check)"
        },
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            snippet = resp.read(8192).decode("utf-8", errors="replace")
            return {
                "status": int(resp.status),
                "location": resp.headers.get("Location"),
                "body": snippet,
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        location = exc.headers.get("Location") if exc.headers else None
        snippet = ""
        try:
            snippet = exc.read(4096).decode("utf-8", errors="replace")
        except Exception:
            snippet = ""
        return {
            "status": int(exc.code),
            "location": location,
            "body": snippet,
            "error": None,
        }
    except (TimeoutError, socket.timeout) as exc:
        return {"status": None, "location": None, "body": "", "error": f"timeout: {exc}"}
    except urllib.error.URLError as exc:
        reason = str(exc.reason)
        if isinstance(exc.reason, (TimeoutError, socket.timeout)) or "timed out" in reason.lower():
            return {"status": None, "location": None, "body": "", "error": f"timeout: {reason}"}
        return {"status": None, "location": None, "body": "", "error": f"network_error: {reason}"}


def make_fixture_transport(responses: dict[str, dict[str, Any]]) -> Callable[[str, float], dict[str, Any]]:
    """Build an offline deterministic transport backed by fixture mappings."""

    def _transport(url: str, timeout: float) -> dict[str, Any]:
        if url not in responses:
            return {
                "status": None,
                "location": None,
                "body": "",
                "error": f"fixture_missing: {url}",
            }
        return dict(responses[url])

    return _transport


def resolve_redirect_chain(
    entry: CourseEntry,
    transport: Callable[[str, float], dict[str, Any]],
    *,
    max_hops: int = 5,
    timeout: float = 10.0,
    observation_date: str | None = None,
) -> RedirectResult:
    """Resolve redirects within a bounded request budget without auto-removing links."""
    obs_date = observation_date or datetime.date.today().isoformat()
    budget_limit = max_hops + 1
    current_url = entry.url
    visited: set[str] = {current_url}
    hops: list[HopRecord] = []
    saw_permanent = False
    saw_temporary = False

    for step in range(1, budget_limit + 1):
        response = transport(current_url, timeout)
        error = response.get("error")
        status = response.get("status")
        location = response.get("location")
        body = response.get("body", "")

        if error:
            hops.append(HopRecord(hop=step, status=None, from_url=current_url, location=None))
            return RedirectResult(
                line_number=entry.line_number,
                section=entry.section,
                title=entry.title,
                original_url=entry.url,
                classification="transient_failure",
                recommended_action="keep_and_retry_later",
                final_official_url=None,
                observation_date=obs_date,
                requests_used=step,
                budget_limit=budget_limit,
                allow_auto_remove=False,
                hops=hops,
                detail=error,
            )

        if status in REDIRECT_STATUSES:
            next_url = urllib.parse.urljoin(current_url, location or "")
            hops.append(HopRecord(hop=step, status=status, from_url=current_url, location=next_url))
            if not location:
                return RedirectResult(
                    line_number=entry.line_number,
                    section=entry.section,
                    title=entry.title,
                    original_url=entry.url,
                    classification="transient_failure",
                    recommended_action="manual_review_keep",
                    final_official_url=None,
                    observation_date=obs_date,
                    requests_used=step,
                    budget_limit=budget_limit,
                    allow_auto_remove=False,
                    hops=hops,
                    detail=f"redirect status {status} missing Location header",
                )
            if _looks_like_login_wall(next_url, None, ""):
                return RedirectResult(
                    line_number=entry.line_number,
                    section=entry.section,
                    title=entry.title,
                    original_url=entry.url,
                    classification="login_wall",
                    recommended_action="manual_review_access_note",
                    final_official_url=next_url,
                    observation_date=obs_date,
                    requests_used=step,
                    budget_limit=budget_limit,
                    allow_auto_remove=False,
                    hops=hops,
                    detail=f"redirected toward authentication gate: {next_url}",
                )
            if next_url in visited:
                return RedirectResult(
                    line_number=entry.line_number,
                    section=entry.section,
                    title=entry.title,
                    original_url=entry.url,
                    classification="redirect_loop",
                    recommended_action="manual_review_keep",
                    final_official_url=None,
                    observation_date=obs_date,
                    requests_used=step,
                    budget_limit=budget_limit,
                    allow_auto_remove=False,
                    hops=hops,
                    detail=f"redirect cycle detected at {next_url}",
                )
            if step >= budget_limit:
                return RedirectResult(
                    line_number=entry.line_number,
                    section=entry.section,
                    title=entry.title,
                    original_url=entry.url,
                    classification="redirect_loop",
                    recommended_action="manual_review_keep",
                    final_official_url=None,
                    observation_date=obs_date,
                    requests_used=step,
                    budget_limit=budget_limit,
                    allow_auto_remove=False,
                    hops=hops,
                    detail=f"bounded redirect budget ({max_hops} hops) exceeded",
                )
            if status in PERMANENT_REDIRECTS:
                saw_permanent = True
            else:
                saw_temporary = True
            visited.add(next_url)
            current_url = next_url
            continue

        hops.append(HopRecord(hop=step, status=status, from_url=current_url, location=None))

        if _looks_like_login_wall(current_url, status, body):
            return RedirectResult(
                line_number=entry.line_number,
                section=entry.section,
                title=entry.title,
                original_url=entry.url,
                classification="login_wall",
                recommended_action="manual_review_access_note",
                final_official_url=current_url,
                observation_date=obs_date,
                requests_used=step,
                budget_limit=budget_limit,
                allow_auto_remove=False,
                hops=hops,
                detail=f"authentication wall detected (HTTP {status})",
            )

        if status in TRANSIENT_STATUSES:
            return RedirectResult(
                line_number=entry.line_number,
                section=entry.section,
                title=entry.title,
                original_url=entry.url,
                classification="transient_failure",
                recommended_action="keep_and_retry_later",
                final_official_url=None,
                observation_date=obs_date,
                requests_used=step,
                budget_limit=budget_limit,
                allow_auto_remove=False,
                hops=hops,
                detail=f"transient HTTP status {status}; do not remove entry",
            )

        if status is not None and 200 <= status < 300:
            if len(hops) == 1:
                classification = "ok_direct"
                action = "keep_unchanged"
                detail = f"direct HTTP {status} response with 0 redirects"
            elif saw_permanent and not saw_temporary:
                classification = "moved_permanently"
                action = "recommend_update_with_manual_review"
                detail = f"permanent redirect chain resolved to {current_url} on {obs_date}"
            else:
                classification = "temporary_redirect"
                action = "keep_original_url"
                detail = f"temporary redirect resolved to {current_url} on {obs_date}"
            return RedirectResult(
                line_number=entry.line_number,
                section=entry.section,
                title=entry.title,
                original_url=entry.url,
                classification=classification,
                recommended_action=action,
                final_official_url=current_url,
                observation_date=obs_date,
                requests_used=step,
                budget_limit=budget_limit,
                allow_auto_remove=False,
                hops=hops,
                detail=detail,
            )

        return RedirectResult(
            line_number=entry.line_number,
            section=entry.section,
            title=entry.title,
            original_url=entry.url,
            classification="client_or_unknown_error",
            recommended_action="manual_review_browser_confirm",
            final_official_url=current_url,
            observation_date=obs_date,
            requests_used=step,
            budget_limit=budget_limit,
            allow_auto_remove=False,
            hops=hops,
            detail=f"HTTP {status}; browser confirmation required before any removal",
        )

    raise AssertionFailure("Unreachable loop exit")


def _assert_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionFailure(f"{label}: expected {expected!r}, got {actual!r}")


def run_self_test(fixture_dir: Path = DEFAULT_FIXTURE_DIR, target_file: Path = DEFAULT_TARGET_FILE) -> dict[str, Any]:
    """Run deterministic offline self-tests and verify failure-exit semantics."""
    cases_path = fixture_dir / "cases.json"
    entries_path = fixture_dir / "entries.md"
    payload = json.loads(cases_path.read_text(encoding="utf-8"))
    obs_date = payload["observation_date"]
    responses = payload["responses"]
    expected_cases = payload["cases"]
    transport = make_fixture_transport(responses)

    fixture_entries = parse_markdown_entries(entries_path, selected_urls=None)
    _assert_equal(len(fixture_entries), len(expected_cases), "fixture entry count")

    case_results = []
    for entry, expected in zip(fixture_entries, expected_cases):
        _assert_equal(entry.line_number, expected["line_number"], f"{entry.title} line_number")
        result = resolve_redirect_chain(
            entry,
            transport,
            max_hops=payload.get("max_hops", 5),
            timeout=1.0,
            observation_date=obs_date,
        )
        _assert_equal(result.classification, expected["classification"], f"{entry.title} classification")
        _assert_equal(result.final_official_url, expected["final_official_url"], f"{entry.title} final_official_url")
        _assert_equal(result.allow_auto_remove, False, f"{entry.title} allow_auto_remove")
        _assert_equal(result.observation_date, obs_date, f"{entry.title} observation_date")
        if result.requests_used > result.budget_limit:
            raise AssertionFailure(f"{entry.title} exceeded budget limit")
        case_results.append({
            "title": entry.title,
            "line_number": entry.line_number,
            "expected": expected,
            "actual": {
                "classification": result.classification,
                "final_official_url": result.final_official_url,
                "allow_auto_remove": result.allow_auto_remove,
                "observation_date": result.observation_date,
                "requests_used": result.requests_used,
            },
            "passed": True,
        })

    # Verify target repository scoping preserves exact line numbers
    scoped_entries = parse_markdown_entries(target_file, selected_urls=SELECTED_URLS)
    _assert_equal(len(scoped_entries), 3, "scoped courses/free-courses-fi.md count")
    _assert_equal(
        [(e.line_number, e.url) for e in scoped_entries],
        [
            (11, "https://tim.jyu.fi/view/kurssit/tie/ohj1/moniste/Ohjelmointi-1"),
            (16, "https://www.elementsofai.com/fi/"),
            (17, "https://koodiaapinen.fi"),
        ],
        "scoped entry line numbers",
    )

    # Verify failing assertion reliably raises AssertionFailure (non-zero exit path)
    negative_caught = False
    try:
        _assert_equal("redirect_loop", "ok_direct", "synthetic failing assertion")
    except AssertionFailure:
        negative_caught = True
    _assert_equal(negative_caught, True, "failing assertion detection")

    return {
        "task": "R10-T042",
        "tool_version": f"python {platform.python_version()}",
        "status": "PASS",
        "cases_passed": len(case_results),
        "scoped_entries_found": len(scoped_entries),
        "negative_assertion_verified": negative_caught,
        "case_results": case_results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="R10-T042 scoped redirect verification checker.")
    parser.add_argument("--file", type=Path, default=DEFAULT_TARGET_FILE, help="Target markdown file")
    parser.add_argument("--live", action="store_true", help="Probe the 3 fixed entries serially with timeout")
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    parser.add_argument("--max-hops", type=int, default=5, help="Maximum redirect hops before stopping")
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
                    f"[PASS] R10-T042 self-test: {report['cases_passed']} fixture cases passed, "
                    f"{report['scoped_entries_found']} scoped entries verified, "
                    f"negative-assertion check={report['negative_assertion_verified']}."
                )
            return 0

        entries = parse_markdown_entries(args.file, selected_urls=SELECTED_URLS)
        if len(entries) != len(SELECTED_URLS):
            raise AssertionFailure(f"Expected {len(SELECTED_URLS)} scoped entries, found {len(entries)}")

        if args.live:
            results = [
                asdict(
                    resolve_redirect_chain(
                        entry,
                        live_transport,
                        max_hops=args.max_hops,
                        timeout=args.timeout,
                    )
                )
                for entry in entries
            ]
        else:
            results = [
                {
                    "line_number": e.line_number,
                    "section": e.section,
                    "title": e.title,
                    "url": e.url,
                    "mode": "offline_scope_inventory",
                    "allow_auto_remove": False,
                }
                for e in entries
            ]

        output = {
            "task": "R10-T042",
            "target_file": str(args.file.relative_to(REPO_ROOT)) if args.file.is_relative_to(REPO_ROOT) else str(args.file),
            "live_probed": args.live,
            "entries": results,
        }
        if args.json:
            print(json.dumps(output, indent=2, ensure_ascii=False))
        else:
            for item in results:
                if args.live:
                    print(
                        f"L{item['line_number']} [{item['section']}] {item['title']} -> "
                        f"{item['classification']} ({item['recommended_action']}) final={item['final_official_url']}"
                    )
                else:
                    print(f"L{item['line_number']} [{item['section']}] {item['title']} -> {item['url']}")
        return 0
    except AssertionFailure as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
