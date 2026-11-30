#!/usr/bin/env python3
"""Classify HTTP results for the three Khmer course playlists in issue #24."""

import argparse
from http.client import HTTPException
from io import BytesIO
import json
from pathlib import Path
import re
import socket
import sys
from typing import NamedTuple
import unittest
from unittest.mock import Mock, call
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


HERE = Path(__file__).resolve().parent
CATALOGUE = Path("courses/free-courses-km.md")
FIXTURES = HERE / "fixtures/r10-t037"
TIMEOUT = 5
SELECTED = {
    "https://youtube.com/playlist?list=PLB5U9f77LXqL-IC2MAoaKl1tJOuiQZbZQ": "Computer Science",
    "https://youtube.com/playlist?list=PL9nDNu0HsFZk6qC7nfhdYbnB-B9wyfKV9": "Flutter",
    "https://youtube.com/playlist?list=PLVY9IbkulBUiKDrT5BFcMKXxtk4b0IJIX": "Flutter",
}
HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
ENTRY = re.compile(r"^\* \[([^\]]+)\]\((https://[^\s)]+)\)")
HTTP_LABELS = {
    403: "forbidden",
    404: "missing_unconfirmed",
    410: "missing_unconfirmed",
    429: "rate_limited",
}
SUCCESS = {"http_success", "get_fallback_success"}


class CatalogueEntry(NamedTuple):
    line: int
    title: str
    url: str


def select_entries(source):
    entries, errors = [], []
    section = None
    seen = {}
    for number, line in enumerate(source.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            section = heading[2] if heading[1] == "###" else None
        entry = ENTRY.match(line)
        if not entry:
            continue
        title, url = entry.groups()
        if url not in SELECTED or SELECTED[url] != section:
            continue
        if url in seen:
            errors.append(f"line {number}: duplicate assigned URL (first at line {seen[url]}): {url}")
        else:
            seen[url] = number
            entries.append(CatalogueEntry(number, title, url))

    for url, section in SELECTED.items():
        if url not in seen:
            errors.append(f"Missing assigned URL under {section}: {url}")
    return entries, errors


class PreserveHeadRedirect(HTTPRedirectHandler):
    max_redirections = 3

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None and req.get_method() == "HEAD":
            redirected.method = "HEAD"
        return redirected


def request_status(url, method):
    request = Request(url, method=method, headers={"User-Agent": "FreeProgrammingBooks-R10-T037/1.0"})
    with build_opener(PreserveHeadRedirect()).open(request, timeout=TIMEOUT) as response:
        return response.status


def observe(url, method, send):
    try:
        return send(url, method)
    except HTTPError as error:
        with error:
            return error.code
    except (OSError, HTTPException) as error:
        reason = error.reason if isinstance(error, URLError) else error
        if isinstance(reason, (socket.timeout, TimeoutError)):
            return "timeout"
        if isinstance(reason, socket.gaierror):
            return "dns_failure"
        return "network_error"


def probe(url, send=request_status):
    status = observe(url, "HEAD", send)
    attempts = [f"HEAD {status}"]
    used_get = status in (405, 501)
    if used_get:
        status = observe(url, "GET", send)
        attempts.append(f"GET {status}")

    if isinstance(status, int):
        if 200 <= status < 300:
            label = "get_fallback_success" if used_get else "http_success"
        else:
            label = HTTP_LABELS.get(status, "http_error")
    else:
        label = status
    return label, attempts


def fixture_result(url, value):
    if isinstance(value, int) and value >= 400:
        return HTTPError(url, value, "fixture response", {}, BytesIO())
    if value == "socket_timeout":
        return socket.timeout("fixture read timed out")
    if value == "wrapped_timeout":
        return URLError(TimeoutError("fixture connection timed out"))
    if value == "dns_failure":
        return URLError(socket.gaierror(socket.EAI_NONAME, "fixture DNS failure"))
    if value == "connection_error":
        return URLError(ConnectionError("fixture connection failure"))
    return value


class FixtureTests(unittest.TestCase):
    def test_probe_cases(self):
        url = next(iter(SELECTED))
        cases = json.loads((FIXTURES / "http-cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["name"]):
                send = Mock(side_effect=[fixture_result(url, value) for _, value in case["requests"]])
                label, attempts = probe(url, send)
                self.assertEqual((label, attempts), (case["label"], case["attempts"]))
                self.assertEqual(send.call_args_list, [call(url, method) for method, _ in case["requests"]])
                print(f"{case['name']}: expected {case['label']}, actual {label} ({', '.join(attempts)})")

    def test_catalogue_scope_and_line_numbers(self):
        source = (FIXTURES / "catalogue.md").read_text(encoding="utf-8")
        entries, errors = select_entries(source)
        self.assertEqual([entry.line for entry in entries], [7, 11, 12])
        self.assertEqual([entry.url for entry in entries], list(SELECTED))
        self.assertEqual(entries[0].title, "ចំនេះដឹងទូទៅ")
        self.assertEqual(errors, [])

    def test_head_survives_redirect(self):
        handler = PreserveHeadRedirect()
        request = Request(next(iter(SELECTED)), method="HEAD")
        target = request.full_url.replace("youtube.com", "www.youtube.com")
        redirected = handler.redirect_request(request, None, 301, "Moved", {}, target)
        self.assertEqual(redirected.get_method(), "HEAD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--self-test", action="store_true", help="run the offline fixtures")
    mode.add_argument("--live", action="store_true", help="probe the three assigned URLs")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(FixtureTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1

    path = HERE.parents[1] / CATALOGUE
    try:
        entries, errors = select_entries(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        print(f"{path}: {error}", file=sys.stderr)
        return 2

    print(CATALOGUE, flush=True)
    failed = bool(errors)
    for error in errors:
        print(error)
    for entry in entries:
        prefix = f"line {entry.line}: {entry.title} — {entry.url}"
        if not args.live:
            print(prefix)
            continue
        label, attempts = probe(entry.url)
        print(f"{prefix} — {label} ({', '.join(attempts)})", flush=True)
        if label == "missing_unconfirmed":
            print("  Verify the playlist in a browser before proposing removal.", flush=True)
        failed |= label not in SUCCESS
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
