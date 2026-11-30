#!/usr/bin/env python3
"""R10-T046: offline parser and validator for the Finnish podcast list."""
import re
import socket
import sys
import unittest
import urllib.request
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
LIST = HERE.parents[1] / "casts/free-podcasts-screencasts-fi.md"
FIXTURES = HERE / "fixtures/r10-t046"
TITLES = ["Kahvit näppikselle", "Koodarikuiskaajan podcast", "Koodia pinnan alla"]
# URL may contain one level of balanced parentheses.
ENTRY = re.compile(
    r"^\* \[(?P<title>[^\]]+)\]\((?P<url>(?:[^()\s]|\([^()\s]*\))+)\)"
    r" - (?P<creator>.+?) \((?P<kind>podcast|screencast)\)$")


def parse(text):
    """Return (rows, errors); each bullet line lands in exactly one, with its line number."""
    rows, errors = [], []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.lstrip().startswith(("*", "-", "+")):
            continue
        match = ENTRY.match(line.rstrip())
        if not match:
            errors.append((number, "malformed row"))
            continue
        url = urlsplit(match["url"])
        if url.scheme not in ("http", "https") or not url.netloc:
            errors.append((number, "not an absolute http(s) URL"))
        else:
            rows.append(dict(match.groupdict(), line=number))
    return rows, errors


def live(rows):
    for row in rows:  # optional, sequential, never changes the list
        try:
            with urllib.request.urlopen(row["url"], timeout=20) as reply:
                print(row["line"], reply.status, reply.geturl())
        except (OSError, ValueError) as error:
            print(row["line"], "UNVERIFIED (keep link):", error, row["url"])


class SelfTest(unittest.TestCase):
    def setUp(self):
        for name in ("socket.socket.connect", "socket.create_connection", "socket.getaddrinfo"):
            patcher = mock.patch(name, side_effect=AssertionError("network used"))
            patcher.start()
            self.addCleanup(patcher.stop)

    def parsed(self, name):
        return parse((FIXTURES / name).read_text(encoding="utf-8"))

    def test_network_is_off(self):
        with self.assertRaises(AssertionError):
            socket.create_connection(("example.org", 80))

    def test_valid_and_unusual_urls(self):
        rows, errors = self.parsed("valid.md")
        self.assertEqual(errors, [])
        self.assertEqual([(r["line"], r["url"]) for r in rows], [
            (3, "https://example.org/plain"),
            (4, "https://example.org/a%20b%C3%B6"),
            (5, "https://example.org/näppis"),
            (6, "https://example.org/wiki/C_(kieli)"),
            (7, "https://example.org/s?q=1&r=2#osa")])

    def test_malformed_rows(self):
        rows, errors = self.parsed("malformed.md")
        self.assertEqual(rows, [])
        self.assertEqual(errors, [
            (3, "malformed row"), (4, "malformed row"), (5, "malformed row"),
            (6, "malformed row"), (7, "not an absolute http(s) URL"), (8, "malformed row")])


def main():
    if "--self-test" in sys.argv:
        result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(SelfTest))
        return 0 if result.wasSuccessful() else 1
    rows, errors = parse(LIST.read_text(encoding="utf-8"))
    selected = [r for r in rows if r["title"] in TITLES]
    print("selected entries found: %d/%d" % (len(selected), len(TITLES)))
    for row in selected:
        print("line %d | %s | %s" % (row["line"], row["title"], row["url"]))
    for number, message in errors:
        print("line %d | %s" % (number, message))
    if "--live" in sys.argv:
        live(selected)
    return 1 if errors or len(selected) != len(TITLES) else 0


if __name__ == "__main__":
    sys.exit(main())
