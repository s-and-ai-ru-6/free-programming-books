#!/usr/bin/env python3
"""Bounded redirect verification for selected Bangla course entries."""

import argparse
import re
import socket
import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Tuple
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FILE = ROOT / "courses" / "free-courses-bn.md"

SELECTED = (
    "Android Bangla Tutorials",
    "Android Firebase Bangla Tutorials",
    "Android SQLite Database Bangla Tutorials",
)


@dataclass
class Result:
    status: str
    final_url: str
    chain: Tuple[str, ...]
    detail: str = ""


def resolve_chain(start_url: str, responses: Dict[str, object],
                  max_requests: int = 5) -> Result:
    """Resolve a simulated redirect chain using offline fixtures."""
    current = start_url
    visited = set()
    chain = []
    requests = 0

    while True:
        if current in visited:
            return Result("redirect_loop", current, tuple(chain))

        if requests >= max_requests:
            return Result("budget_exceeded", current, tuple(chain))

        visited.add(current)
        chain.append(current)
        requests += 1

        response = responses.get(current)
        if response is None or response == "TIMEOUT":
            return Result("timeout", current, tuple(chain))

        if isinstance(response, (tuple, list)):
            status, location = response
        else:
            status, location = response, None

        if status == 200:
            return Result("success", current, tuple(chain))

        if status in (301, 302, 303, 307, 308):
            if not location:
                return Result("invalid_redirect", current, tuple(chain))
            current = urljoin(current, location)
            continue

        if status in (401, 403):
            return Result("login_or_access_wall", current, tuple(chain))

        if status == 429 or status >= 500:
            return Result("transient_failure", current, tuple(chain))

        return Result("http_failure", current, tuple(chain),
                      "HTTP status: {}".format(status))


class NoRedirect(HTTPRedirectHandler):
    """Expose redirects so this checker can count and inspect each hop."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def live_check(start_url: str, timeout: float = 5,
               max_requests: int = 5) -> Result:
    """Check a URL sequentially with a timeout and bounded redirect count."""
    opener = build_opener(NoRedirect())
    current = start_url
    visited = set()
    chain = []

    for _ in range(max_requests):
        if current in visited:
            return Result("redirect_loop", current, tuple(chain))

        visited.add(current)
        chain.append(current)

        request = Request(
            current,
            headers={"User-Agent": "R10-T032-Redirect-Checker/1.0"},
        )

        try:
            response = opener.open(request, timeout=timeout)
            status = response.getcode()
            final_url = response.geturl()
            response.close()

        except HTTPError as error:
            status = error.code
            location = error.headers.get("Location")
            error.close()

            if status in (301, 302, 303, 307, 308):
                if not location:
                    return Result("invalid_redirect", current, tuple(chain))
                current = urljoin(current, location)
                continue

            if status in (401, 403):
                return Result("login_or_access_wall", current, tuple(chain))

            if status == 429 or status >= 500:
                return Result("transient_failure", current, tuple(chain),
                              "HTTP status: {}".format(status))

            return Result("http_failure", current, tuple(chain),
                          "HTTP status: {}".format(status))

        except (socket.timeout, TimeoutError):
            return Result("timeout", current, tuple(chain))

        except URLError as error:
            if isinstance(error.reason, (socket.timeout, TimeoutError)):
                return Result("timeout", current, tuple(chain))
            return Result("transient_failure", current, tuple(chain),
                          str(error.reason))

        if status == 200:
            return Result("success", final_url, tuple(chain))

        return Result("http_failure", current, tuple(chain),
                      "HTTP status: {}".format(status))

    return Result("budget_exceeded", current, tuple(chain))


def selected_entries(path: Path):
    found = []
    for number, line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), 1):
        for title in SELECTED:
            if title in line:
                urls = re.findall(r"https?://[^\s)\]]+", line)
                url = urls[-1].rstrip(")") if urls else None
                found.append((number, title, line.strip(), url))
                break
    return found


def report(path: Path, live=False, timeout=5, max_requests=5):
    entries = selected_entries(path)

    print("R10-T032 Redirect Verification Report")
    print("File: {}".format(path))
    print("Selected entries found: {}".format(len(entries)))

    for number, title, line, url in entries:
        print("\nLine {}: {}".format(number, title))
        print("  {}".format(line))

        if live:
            if not url:
                print("  LIVE RESULT: URL could not be extracted")
                continue

            result = live_check(url, timeout, max_requests)
            print("  LIVE RESULT: {}".format(result.status))
            print("  Final URL: {}".format(result.final_url))
            print("  Redirect chain: {}".format(" -> ".join(result.chain)))
            print("  Detail: {}".format(result.detail or "None"))

    missing = [title for title in SELECTED
               if not any(item[1] == title for item in entries)]

    if missing:
        print("\nMISSING ENTRIES")
        for title in missing:
            print("  {}".format(title))
    else:
        print("\nAll three assigned entries were found.")

    if live:
        print("Observation date: {}".format(
            datetime.now().astimezone().isoformat(timespec="seconds")))

    print("No catalogue links were changed.")


class RedirectTests(unittest.TestCase):

    def test_offline_200(self):
        result = resolve_chain(
            "https://example.test/a", {"https://example.test/a": 200})
        self.assertEqual(result.status, "success")

    def test_301_to_200(self):
        result = resolve_chain(
            "https://example.test/old",
            {
                "https://example.test/old": (301, "/new"),
                "https://example.test/new": 200,
            },
        )
        self.assertEqual(result.status, "success")
        self.assertEqual(result.final_url, "https://example.test/new")
        self.assertEqual(len(result.chain), 2)

    def test_redirect_loop(self):
        result = resolve_chain(
            "https://example.test/a",
            {
                "https://example.test/a": (301, "/b"),
                "https://example.test/b": (302, "/a"),
            },
        )
        self.assertEqual(result.status, "redirect_loop")

    def test_timeout(self):
        result = resolve_chain(
            "https://example.test/a",
            {"https://example.test/a": "TIMEOUT"},
        )
        self.assertEqual(result.status, "timeout")

    def test_login_wall(self):
        result = resolve_chain(
            "https://example.test/private",
            {"https://example.test/private": 403},
        )
        self.assertEqual(result.status, "login_or_access_wall")

    def test_request_budget(self):
        result = resolve_chain(
            "https://example.test/a",
            {
                "https://example.test/a": (301, "/b"),
                "https://example.test/b": (301, "/c"),
                "https://example.test/c": 200,
            },
            max_requests=2,
        )
        self.assertEqual(result.status, "budget_exceeded")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--live", action="store_true",
                        help="Check only the three selected URLs live.")
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--max-requests", type=int, default=5)
    args = parser.parse_args()

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(RedirectTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)

    if args.timeout <= 0 or args.max_requests <= 0:
        parser.error("Timeout and request budget must be positive.")

    if not args.file.is_file():
        parser.error("Catalogue file not found: {}".format(args.file))

    report(args.file, args.live, args.timeout, args.max_requests)


if __name__ == "__main__":
    main()
