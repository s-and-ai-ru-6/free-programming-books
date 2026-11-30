#!/usr/bin/env python3
"""R10-T047: classify link-check failures for the selected Swedish books."""
import re
import socket
import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

LIST = Path(__file__).resolve().parents[2] / "books/free-programming-books-sv.md"
TITLES = ["C-programmering", "Programmera spel i C++ för nybörjare", "Pro Git"]
ENTRY = re.compile(r"^\* \[(?P<title>[^\]]+)\]\((?P<url>(?:[^()\s]|\([^()\s]*\))+)\)")
HEADERS = {"User-Agent": "course-link-check/1.0"}


def parse(text):
    return [dict(m.groupdict(), line=n) for n, line in enumerate(text.splitlines(), 1)
            for m in [ENTRY.match(line)] if m]


def request(url, method, timeout):
    req = urllib.request.Request(url, method=method, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as reply:
        return reply.status


def classify(url, timeout=15):
    try:
        try:
            request(url, "HEAD", timeout)
        except urllib.error.HTTPError as error:
            if error.code not in (405, 501):
                raise
            request(url, "GET", timeout)
            return "success-get-fallback"
        return "success"
    except urllib.error.HTTPError as error:
        return {403: "forbidden", 404: "missing", 410: "missing",
                429: "rate-limited"}.get(error.code, "http-error")
    except OSError as error:
        reason = getattr(error, "reason", error)
        if isinstance(reason, socket.gaierror):
            return "dns-failure"
        if isinstance(reason, socket.timeout):
            return "timeout"
        return "connection-error"


def advice(label, manually_confirmed=False):
    if label.startswith("success"):
        return "keep"
    if label == "missing":
        return "remove" if manually_confirmed else "confirm in a browser"
    return "keep, recheck later"


class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        if self.path == "/slow":
            time.sleep(1)
        if self.path == "/nohead":
            return self.reply(405)
        self.reply(int(self.path[1:]) if self.path[1:].isdigit() else 200)

    def do_GET(self):
        self.reply(200)

    def reply(self, code):
        try:
            self.send_response(code)
            self.send_header("Content-Length", "0")
            self.end_headers()
        except OSError:
            pass  # the client already timed out

    def log_message(self, *args):
        pass


class SelfTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        # ignore any system proxy so fixtures stay on this machine
        urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler({})))

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_http_labels(self):
        for path, expected in [("/200", "success"), ("/403", "forbidden"), ("/404", "missing"),
                               ("/429", "rate-limited"), ("/500", "http-error"), ("/nohead", "success-get-fallback")]:
            with self.subTest(path=path):
                self.assertEqual(classify(self.base + path, timeout=5), expected)

    def test_required_cases_have_distinct_labels(self):
        labels = {classify(self.base + p, timeout=0.2) for p in ("/200", "/404", "/429", "/nohead", "/slow")}
        self.assertEqual(len(labels), 5)

    def test_timeout(self):
        self.assertEqual(classify(self.base + "/slow", timeout=0.2), "timeout")

    def test_dns_failure(self):
        with mock.patch("socket.getaddrinfo", side_effect=socket.gaierror(8, "unknown host")):
            self.assertEqual(classify("http://missing.invalid/"), "dns-failure")

    def test_removal_needs_manual_confirmation(self):
        self.assertEqual(advice("missing"), "confirm in a browser")
        self.assertEqual(advice("missing", True), "remove")
        for label in ("timeout", "rate-limited", "forbidden", "dns-failure", "connection-error"):
            self.assertNotEqual(advice(label, True), "remove")


def main():
    if "--self-test" in sys.argv:
        result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(SelfTest))
        return 0 if result.wasSuccessful() else 1
    rows = [r for r in parse(LIST.read_text(encoding="utf-8")) if r["title"] in TITLES]
    print("selected entries found: %d/%d" % (len(rows), len(TITLES)))
    for row in rows:
        if "--live" in sys.argv:
            label = classify(row["url"])
            print("line %d | %s | %s | %s" % (row["line"], row["url"], label, advice(label)))
        else:
            print("line %d | %s" % (row["line"], row["url"]))
    return 0 if len(rows) == len(TITLES) else 1


if __name__ == "__main__":
    sys.exit(main())
