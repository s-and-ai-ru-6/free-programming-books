#!/usr/bin/env python3
"""R10-T049: record what a signed-out visitor needs to open the selected Kannada playlists."""
import json
import re
import sys
import unittest
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
LIST = HERE.parents[1] / "courses/free-courses-kn.md"
FIXTURES = HERE / "fixtures/r10-t049/cases.json"
IDS = ["PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb", "PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik",
       "PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD"]
ENTRY = re.compile(r"^\* \[(?P<title>[^\]]+)\]\((?P<url>\S+?)\)(?: - (?P<creator>.+?))?\s*$")


def parse(text):
    return [dict(m.groupdict(), line=n) for n, line in enumerate(text.splitlines(), 1)
            for m in [ENTRY.match(line)] if m]


def label(status, final_url, body):
    """Only positive evidence counts; anything ambiguous stays unverified."""
    url = urlsplit(final_url)
    if url.hostname == "accounts.google.com":
        return "sign-in required"
    if (status == 200 and url.hostname == "www.youtube.com" and url.path == "/playlist"
            and '"numVideosText"' in body):
        return "playlist public without sign-in"
    return "unverified"


def live(rows):
    for row in rows:  # sequential; urllib keeps no cookies and no credentials are sent
        try:
            with urllib.request.urlopen(row["url"], timeout=25) as reply:
                body = reply.read().decode("utf-8", "replace")
                result = label(reply.status, reply.geturl(), body)
                print(row["line"], reply.status, result, reply.geturl())
        except OSError as error:
            print(row["line"], "unverified", error, row["url"])


class SelfTest(unittest.TestCase):
    def test_labels(self):
        for case in json.loads(FIXTURES.read_text(encoding="utf-8")):
            with self.subTest(case["name"]):
                self.assertEqual(label(case["status"], case["url"], case["body"]), case["expected"])

    def test_parse_keeps_line_numbers(self):
        rows = parse("### C\n\n* [ಕನ್ನಡ](https://youtube.com/playlist?list=x) - A  \n")
        self.assertEqual([(r["line"], r["title"], r["creator"]) for r in rows], [(3, "ಕನ್ನಡ", "A")])


def main():
    if "--self-test" in sys.argv:
        result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(SelfTest))
        return 0 if result.wasSuccessful() else 1
    rows = [r for r in parse(LIST.read_text(encoding="utf-8"))
            if r["url"].partition("list=")[2] in IDS]
    print("selected entries found: %d/%d" % (len(rows), len(IDS)))
    for row in rows:
        print("line %d | %s | %s" % (row["line"], row["title"], row["url"]))
    if "--live" in sys.argv:
        live(rows)
    return 0 if len(rows) == len(IDS) else 1


if __name__ == "__main__":
    sys.exit(main())
