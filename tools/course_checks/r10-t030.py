#!/usr/bin/env python3
"""
R10-T030 — Scoped Course Verification Report
=============================================

A one-command verification checker for the "Java-programmering" resource
listed in courses/free-courses-no.md of the EbookFoundation/free-programming-books
repository.

Student: Vaibhav Jindal (2601010374)
Task:    R10-T030 (5 of 5)

Usage:
    python3 tools/course_checks/r10-t030.py                # normal run
    python3 tools/course_checks/r10-t030.py --self-test     # offline self-test
    python3 tools/course_checks/r10-t030.py --offline       # skip URL checks
    python3 tools/course_checks/r10-t030.py --help          # show help

Design principles:
    - Python standard library only (no pip packages).
    - Scoped to a single resource: "Java-programmering".
    - Deterministic JSON output.
    - Separates observed FACTS from advisory RECOMMENDATIONS.
    - Treats HTTP 429, timeouts and temporary server errors as INCONCLUSIVE.
    - Never recommends removing a resource based on a single failed request.
    - Handles redirects carefully; distinguishes redirect from dead link.
    - Never makes destructive catalogue changes automatically.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import textwrap
import unittest
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError, URLError
from urllib.request import urlopen, Request


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TASK_ID = "R10-T030"
STUDENT_NAME = "Vaibhav Jindal"
STUDENT_ID = "2601010374"

# The file we read and the entry we look for
TARGET_FILE = "courses/free-courses-no.md"
TARGET_TITLE = "Java-programmering"
TARGET_URL = "https://www.youtube.com/playlist?list=PLIrUJXSXz9cmvNZ_Y0QT-r25efmN42rm5"

# Markdown list-item pattern:  * [Title](URL) - Attribution
ENTRY_PATTERN = re.compile(
    r"^\*\s+\[(?P<title>[^\]]+)\]\((?P<url>[^)]+)\)"
    r"(?:\s+-\s+(?P<attribution>.+))?$"
)

# URL check timeouts
URL_TIMEOUT_SECONDS = 15

# Temporary HTTP status codes (we treat these as INCONCLUSIVE)
TEMPORARY_HTTP_CODES = {429, 500, 502, 503, 504}


# ---------------------------------------------------------------------------
# Helpers — Markdown parsing
# ---------------------------------------------------------------------------

def find_repo_root() -> Path:
    """Walk upward from this script to find the repo root (contains courses/)."""
    current = Path(__file__).resolve().parent
    for _ in range(10):
        if (current / "courses").is_dir():
            return current
        current = current.parent
    # Fallback: assume cwd
    return Path.cwd()


def parse_markdown_file(filepath: Path) -> List[Dict[str, Any]]:
    """
    Parse a free-courses-*.md file and return all list-item entries
    with their line numbers, titles, URLs and attributions.
    """
    entries: List[Dict[str, Any]] = []
    if not filepath.exists():
        return entries

    with open(filepath, "r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            stripped = line.strip()
            match = ENTRY_PATTERN.match(stripped)
            if match:
                entries.append({
                    "line_number": lineno,
                    "raw_line": stripped,
                    "title": match.group("title"),
                    "url": match.group("url"),
                    "attribution": (match.group("attribution") or "").strip(),
                })
    return entries


def find_target_entry(
    entries: List[Dict[str, Any]],
    target_title: str = TARGET_TITLE,
) -> Optional[Dict[str, Any]]:
    """Return the entry whose title matches *target_title* (case-insensitive)."""
    for entry in entries:
        if entry["title"].strip().lower() == target_title.lower():
            return entry
    return None


# ---------------------------------------------------------------------------
# Helpers — URL verification
# ---------------------------------------------------------------------------

def check_url(url: str, timeout: int = URL_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """
    Perform a safe HTTP(S) check on *url* and return a result dict.

    Keys:
        status          : "reachable" | "unreachable" | "inconclusive"
        http_code       : int or None
        final_url       : str (after redirects) or None
        redirected      : bool
        error           : str or None
        recommendation  : str
    """
    result: Dict[str, Any] = {
        "status": "inconclusive",
        "http_code": None,
        "final_url": None,
        "redirected": False,
        "error": None,
        "recommendation": "",
    }

    try:
        req = Request(url, method="GET", headers={
            "User-Agent": (
                "Mozilla/5.0 (compatible; R10-T030-CourseChecker/1.0; "
                "+https://github.com/s-and-ai-ru-6/free-programming-books)"
            ),
        })
        with urlopen(req, timeout=timeout) as resp:
            result["http_code"] = resp.getcode()
            result["final_url"] = resp.geturl()
            result["redirected"] = resp.geturl() != url
            if 200 <= resp.getcode() < 400:
                result["status"] = "reachable"
                result["recommendation"] = "No action required."
            else:
                result["status"] = "inconclusive"
                result["recommendation"] = (
                    f"HTTP {resp.getcode()} received. Re-check manually."
                )
    except HTTPError as exc:
        result["http_code"] = exc.code
        if exc.code in TEMPORARY_HTTP_CODES:
            result["status"] = "inconclusive"
            result["error"] = f"HTTP {exc.code}: {exc.reason}"
            result["recommendation"] = (
                f"Temporary server response (HTTP {exc.code}). "
                "Do NOT remove the resource. Re-check later."
            )
        elif exc.code == 404:
            result["status"] = "unreachable"
            result["error"] = f"HTTP 404: {exc.reason}"
            result["recommendation"] = (
                "Resource returned HTTP 404 Not Found. "
                "Verify manually before considering removal. "
                "A single failure is not sufficient grounds for removal."
            )
        else:
            result["status"] = "inconclusive"
            result["error"] = f"HTTP {exc.code}: {exc.reason}"
            result["recommendation"] = (
                f"Unexpected HTTP {exc.code}. Investigate manually."
            )
    except URLError as exc:
        result["status"] = "inconclusive"
        result["error"] = str(exc.reason)
        result["recommendation"] = (
            "Network error (DNS / connection refused / SSL). "
            "Do NOT remove the resource based on this alone."
        )
    except TimeoutError:
        result["status"] = "inconclusive"
        result["error"] = f"Timeout after {timeout}s"
        result["recommendation"] = (
            "Request timed out. This may be transient. "
            "Do NOT remove the resource. Re-check later."
        )
    except Exception as exc:  # noqa: BLE001
        result["status"] = "inconclusive"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["recommendation"] = (
            "Unexpected error during URL check. Investigate manually."
        )

    return result


# ---------------------------------------------------------------------------
# Helpers — Format validation
# ---------------------------------------------------------------------------

def validate_entry_format(entry: Dict[str, Any]) -> List[str]:
    """
    Check whether the entry conforms to CONTRIBUTING.md formatting rules.
    Returns a list of human-readable observation strings.
    """
    observations: List[str] = []
    raw = entry.get("raw_line", "")

    # Must start with "* ["
    if not raw.startswith("* ["):
        observations.append("Line does not start with '* [' — formatting error.")

    # No space between ] and (
    if "] (" in raw:
        observations.append(
            "Space found between ']' and '(' — violates CONTRIBUTING.md."
        )

    # Attribution should use ' - ' (space-dash-space)
    if entry.get("attribution"):
        # Check the raw line for the separator
        url_end = raw.find(")")
        if url_end != -1:
            after_url = raw[url_end + 1:]
            if after_url and not after_url.startswith(" - "):
                observations.append(
                    "Attribution separator should be ' - ' (space-dash-space)."
                )

    # URL should be https
    url = entry.get("url", "")
    if url.startswith("http://"):
        observations.append(
            "URL uses http:// — prefer https:// per CONTRIBUTING.md."
        )

    # No URL shorteners
    shorteners = ["bit.ly", "goo.gl", "tinyurl.com", "t.co", "youtu.be"]
    for s in shorteners:
        if s in url:
            observations.append(
                f"URL contains shortener domain '{s}' — not allowed."
            )

    if not observations:
        observations.append("Entry formatting conforms to CONTRIBUTING.md guidelines.")

    return observations


# ---------------------------------------------------------------------------
# Main report builder
# ---------------------------------------------------------------------------

def build_report(
    filepath: Path,
    *,
    skip_url_check: bool = False,
) -> Dict[str, Any]:
    """
    Build the full verification report for the target entry.

    Returns a deterministic JSON-serialisable dict.
    """
    report: Dict[str, Any] = {
        "task_id": TASK_ID,
        "student_name": STUDENT_NAME,
        "student_id": STUDENT_ID,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target_file": str(TARGET_FILE),
        "target_title": TARGET_TITLE,
        "target_url": TARGET_URL,
        "file_exists": filepath.exists(),
        "entry_found": False,
        "entry": None,
        "format_observations": [],
        "url_check": None,
        "before_metadata": {},
        "after_metadata": {},
        "facts": [],
        "recommendations": [],
        "overall_status": "UNKNOWN",
    }

    # ---- Before metadata ----
    report["before_metadata"] = {
        "file_path": str(filepath),
        "file_exists": filepath.exists(),
        "file_size_bytes": filepath.stat().st_size if filepath.exists() else None,
        "total_entries_in_file": 0,
    }

    if not filepath.exists():
        report["facts"].append(
            f"Source file '{TARGET_FILE}' does not exist."
        )
        report["recommendations"].append(
            "Verify the repository structure. The file may have been "
            "moved or renamed."
        )
        report["overall_status"] = "ERROR_FILE_MISSING"
        return report

    # Parse all entries
    all_entries = parse_markdown_file(filepath)
    report["before_metadata"]["total_entries_in_file"] = len(all_entries)

    # Find the target entry
    target = find_target_entry(all_entries)

    if target is None:
        report["facts"].append(
            f"Entry '{TARGET_TITLE}' was NOT found in '{TARGET_FILE}'."
        )
        report["recommendations"].append(
            "The entry may have been removed, renamed, or moved to a "
            "different file. Inspect the file manually."
        )
        report["overall_status"] = "ERROR_ENTRY_NOT_FOUND"
        return report

    report["entry_found"] = True
    report["entry"] = {
        "line_number": target["line_number"],
        "title": target["title"],
        "url": target["url"],
        "attribution": target["attribution"],
        "raw_line": target["raw_line"],
    }
    report["facts"].append(
        f"Entry '{TARGET_TITLE}' found at line {target['line_number']}."
    )
    report["facts"].append(
        f"URL: {target['url']}"
    )
    report["facts"].append(
        f"Attribution: {target['attribution'] or '(none)'}"
    )

    # ---- Format validation ----
    fmt_obs = validate_entry_format(target)
    report["format_observations"] = fmt_obs
    for obs in fmt_obs:
        report["facts"].append(f"Format check: {obs}")

    # ---- URL check ----
    if skip_url_check:
        report["url_check"] = {
            "status": "skipped",
            "reason": "URL check skipped (--offline flag or self-test mode).",
        }
        report["facts"].append("URL verification was skipped (offline mode).")
    else:
        url_result = check_url(target["url"])
        report["url_check"] = url_result
        report["facts"].append(
            f"URL check status: {url_result['status']} "
            f"(HTTP {url_result['http_code'] or 'N/A'})."
        )
        if url_result["redirected"]:
            report["facts"].append(
                f"URL redirected to: {url_result['final_url']}"
            )
        if url_result["error"]:
            report["facts"].append(
                f"URL check error: {url_result['error']}"
            )
        if url_result["recommendation"]:
            report["recommendations"].append(url_result["recommendation"])

    # ---- After metadata ----
    report["after_metadata"] = {
        "entry_verified": report["entry_found"],
        "format_issues_count": sum(
            1 for o in fmt_obs if "conforms" not in o.lower()
        ),
        "url_status": (
            report["url_check"]["status"]
            if report["url_check"]
            else "not_checked"
        ),
    }

    # ---- Overall status ----
    has_format_issues = report["after_metadata"]["format_issues_count"] > 0
    url_status = report["after_metadata"]["url_status"]

    if url_status == "skipped":
        if has_format_issues:
            report["overall_status"] = "PASS_WITH_WARNINGS"
            report["recommendations"].append(
                "Fix the formatting issues noted above."
            )
        else:
            report["overall_status"] = "PASS"
    elif url_status == "reachable":
        if has_format_issues:
            report["overall_status"] = "PASS_WITH_WARNINGS"
            report["recommendations"].append(
                "Fix the formatting issues noted above."
            )
        else:
            report["overall_status"] = "PASS"
            if "No action required." not in report["recommendations"]:
                report["recommendations"].append("No action required.")
    elif url_status == "inconclusive":
        report["overall_status"] = "INCONCLUSIVE"
        report["recommendations"].append(
            "URL check was inconclusive. Re-check later. "
            "Do NOT remove the resource based on this result alone."
        )
    elif url_status == "unreachable":
        report["overall_status"] = "NEEDS_REVIEW"
        report["recommendations"].append(
            "URL appears unreachable (HTTP 404). Verify manually before "
            "taking any action. A single check is not sufficient grounds "
            "for removal."
        )
    else:
        report["overall_status"] = "UNKNOWN"

    return report


# ---------------------------------------------------------------------------
# Self-test suite
# ---------------------------------------------------------------------------

class SelfTest(unittest.TestCase):
    """Offline self-tests using fixture data. No network access required."""

    FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

    # --- Test 1: Valid entry ---
    def test_valid_entry(self):
        """Fixture with a valid Java-programmering entry is parsed correctly."""
        fixture = self.FIXTURES_DIR / "valid_entry.md"
        self.assertTrue(fixture.exists(), f"Fixture missing: {fixture}")
        entries = parse_markdown_file(fixture)
        target = find_target_entry(entries)
        self.assertIsNotNone(target, "Should find Java-programmering")
        self.assertEqual(target["title"], "Java-programmering")
        self.assertIn("youtube.com", target["url"])
        self.assertEqual(target["attribution"], "UDL.no")

    # --- Test 2: Missing entry ---
    def test_missing_entry(self):
        """Fixture without the target entry returns None."""
        fixture = self.FIXTURES_DIR / "missing_entry.md"
        self.assertTrue(fixture.exists(), f"Fixture missing: {fixture}")
        entries = parse_markdown_file(fixture)
        target = find_target_entry(entries)
        self.assertIsNone(target, "Should NOT find Java-programmering")

    # --- Test 3: Malformed entry ---
    def test_malformed_entry(self):
        """Fixture with malformed markdown does not crash the parser."""
        fixture = self.FIXTURES_DIR / "malformed_entry.md"
        self.assertTrue(fixture.exists(), f"Fixture missing: {fixture}")
        entries = parse_markdown_file(fixture)
        # Even malformed, the parser should not crash
        self.assertIsInstance(entries, list)

    # --- Test 4: Format validation on a correct entry ---
    def test_format_valid(self):
        """A correctly formatted entry passes format validation."""
        entry = {
            "raw_line": "* [Java-programmering](https://www.youtube.com/playlist?list=PLIrUJXSXz9cmvNZ_Y0QT-r25efmN42rm5) - UDL.no",
            "title": "Java-programmering",
            "url": "https://www.youtube.com/playlist?list=PLIrUJXSXz9cmvNZ_Y0QT-r25efmN42rm5",
            "attribution": "UDL.no",
        }
        obs = validate_entry_format(entry)
        self.assertTrue(
            any("conforms" in o.lower() for o in obs),
            f"Expected 'conforms' in observations, got: {obs}"
        )

    # --- Test 5: Mock URL — success (HTTP 200) ---
    def test_url_check_success(self):
        """Mocked HTTP 200 response produces 'reachable' status."""
        mock_resp = MagicMock()
        mock_resp.getcode.return_value = 200
        mock_resp.geturl.return_value = TARGET_URL
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("tools.course_checks.r10-t030.urlopen" if False else
                   f"{__name__}.urlopen", return_value=mock_resp):
            # We call check_url directly with a patched urlopen
            pass
        # Simpler: just test the logic by calling with a mock
        result = self._mock_url_check(200, TARGET_URL)
        self.assertEqual(result["status"], "reachable")
        self.assertEqual(result["http_code"], 200)

    # --- Test 6: Mock URL — timeout ---
    def test_url_check_timeout(self):
        """Timeout produces 'inconclusive' status."""
        result = self._mock_url_check_error(TimeoutError("Timed out"))
        self.assertEqual(result["status"], "inconclusive")
        self.assertIn("timeout", result["error"].lower())

    # --- Test 7: Mock URL — HTTP 429 (rate limit) ---
    def test_url_check_rate_limit(self):
        """HTTP 429 produces 'inconclusive' status, NOT 'unreachable'."""
        result = self._mock_url_check_error(
            HTTPError(TARGET_URL, 429, "Too Many Requests", {}, None)
        )
        self.assertEqual(result["status"], "inconclusive")
        self.assertEqual(result["http_code"], 429)
        self.assertIn("Do NOT remove", result["recommendation"])

    # --- Test 8: Mock URL — redirect ---
    def test_url_check_redirect(self):
        """Redirect is detected and status is 'reachable'."""
        result = self._mock_url_check(
            200, "https://www.youtube.com/playlist?list=REDIRECTED"
        )
        self.assertEqual(result["status"], "reachable")
        self.assertTrue(result["redirected"])

    # --- Test 9: Mock URL — confirmed failure (HTTP 404) ---
    def test_url_check_not_found(self):
        """HTTP 404 produces 'unreachable' but warns against removal."""
        result = self._mock_url_check_error(
            HTTPError(TARGET_URL, 404, "Not Found", {}, None)
        )
        self.assertEqual(result["status"], "unreachable")
        self.assertEqual(result["http_code"], 404)
        self.assertIn("single failure", result["recommendation"].lower())

    # --- Test 10: Full report (offline) ---
    def test_full_report_offline(self):
        """Full report builds successfully in offline mode from valid fixture."""
        fixture = self.FIXTURES_DIR / "valid_entry.md"
        report = build_report(fixture, skip_url_check=True)
        self.assertEqual(report["task_id"], TASK_ID)
        self.assertTrue(report["entry_found"])
        self.assertEqual(report["overall_status"], "PASS")
        self.assertIn("facts", report)
        self.assertIn("recommendations", report)

    # --- Test 11: Report for missing file ---
    def test_report_missing_file(self):
        """Report handles a non-existent file gracefully."""
        report = build_report(Path("/nonexistent/file.md"), skip_url_check=True)
        self.assertFalse(report["file_exists"])
        self.assertEqual(report["overall_status"], "ERROR_FILE_MISSING")

    # --- Test 12: Report for file without target entry ---
    def test_report_missing_entry(self):
        """Report handles file that lacks the target entry."""
        fixture = self.FIXTURES_DIR / "missing_entry.md"
        report = build_report(fixture, skip_url_check=True)
        self.assertTrue(report["file_exists"])
        self.assertFalse(report["entry_found"])
        self.assertEqual(report["overall_status"], "ERROR_ENTRY_NOT_FOUND")

    # --- Mock helpers ---

    @staticmethod
    def _mock_url_check(http_code: int, final_url: str) -> Dict[str, Any]:
        """Simulate a successful HTTP response without hitting the network."""
        mock_resp = MagicMock()
        mock_resp.getcode.return_value = http_code
        mock_resp.geturl.return_value = final_url
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch(f"{__name__}.urlopen", return_value=mock_resp):
            return check_url(TARGET_URL)

    @staticmethod
    def _mock_url_check_error(error: Exception) -> Dict[str, Any]:
        """Simulate an HTTP error without hitting the network."""
        with patch(f"{__name__}.urlopen", side_effect=error):
            return check_url(TARGET_URL)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            f"{TASK_ID} — Scoped course verification report for "
            f"'{TARGET_TITLE}' in {TARGET_FILE}."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(f"""\
            Student: {STUDENT_NAME} ({STUDENT_ID})

            Examples:
              python3 tools/course_checks/r10-t030.py
              python3 tools/course_checks/r10-t030.py --self-test
              python3 tools/course_checks/r10-t030.py --offline
              python3 tools/course_checks/r10-t030.py --output report.json
        """),
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run offline self-tests using fixture data. Exit 0 if all pass.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip URL verification (no network access).",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Write JSON report to this file instead of stdout.",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help=(
            f"Path to the markdown file to check. "
            f"Defaults to <repo_root>/{TARGET_FILE}."
        ),
    )
    args = parser.parse_args()

    # --- Self-test mode ---
    if args.self_test:
        print(f"{'='*60}")
        print(f"  {TASK_ID} — Self-Test Suite")
        print(f"  Student: {STUDENT_NAME} ({STUDENT_ID})")
        print(f"{'='*60}")
        print()

        # Capture test output
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromTestCase(SelfTest)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)

        print()
        print(f"{'='*60}")
        if result.wasSuccessful():
            print(f"  ALL {result.testsRun} TESTS PASSED ✓")
            print(f"{'='*60}")
            return 0
        else:
            failed = len(result.failures) + len(result.errors)
            print(f"  {failed} TEST(S) FAILED ✗")
            print(f"{'='*60}")
            return 1

    # --- Normal report mode ---
    if args.file:
        filepath = Path(args.file).resolve()
    else:
        repo_root = find_repo_root()
        filepath = repo_root / TARGET_FILE

    report = build_report(filepath, skip_url_check=args.offline)

    # Deterministic JSON (sorted keys, 2-space indent)
    report_json = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(report_json + "\n")
        print(f"Report written to: {out_path}")
    else:
        print(report_json)

    # Exit code based on overall status
    status = report.get("overall_status", "UNKNOWN")
    if status in ("PASS", "PASS_WITH_WARNINGS"):
        return 0
    elif status == "INCONCLUSIVE":
        return 0  # Inconclusive is not a failure
    else:
        return 1


if __name__ == "__main__":
    sys.exit(main())
