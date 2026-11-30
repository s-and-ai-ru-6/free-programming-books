#!/usr/bin/env python3
"""R10-T045: verify the stored metadata (title, URL, creator, format) of the selected Malayalam books."""
import re
import sys
import unittest
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIST = HERE.parents[1] / "books/free-programming-books-ml.md"
FIXTURES = HERE / "fixtures/r10-t045"
TITLES = ["XI_Computer_Science_Part_I", "XI_Computer_Science_Part_II", "XII_Computer_Science_Part_I"]
ENTRY = re.compile(
    r"^\* \[(?P<title>[^\]]*)\]\((?P<url>\S*)\)"
    r"(?: - (?P<creator>[^()]+?))?(?: \((?P<format>[A-Z]+)\))?\s*$")


def parse(text):
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        match = ENTRY.match(line)
        if match:
            rows.append(dict(match.groupdict(), line=number))
    return rows


def problems(row):
    found = ["missing " + k for k in ("title", "url", "creator", "format") if not row[k]]
    if row["url"] and not row["url"].startswith("https://"):
        found.append("url is not https")
    return found


def live(rows):
    ok = True
    for row in rows:  # one request at a time, three URLs only
        try:
            request = urllib.request.Request(row["url"], method="HEAD")
            with urllib.request.urlopen(request, timeout=20) as reply:
                print(row["line"], reply.status, reply.headers.get("Content-Type"),
                      reply.headers.get("Content-Length"), row["url"])
        except OSError as error:
            ok = False
            print(row["line"], "UNVERIFIED (keep link):", error, row["url"])
    return ok


class SelfTest(unittest.TestCase):
    def rows(self, name):
        return parse((FIXTURES / name).read_text(encoding="utf-8"))

    def test_valid(self):
        rows = self.rows("valid.md")
        self.assertEqual([(r["line"], problems(r)) for r in rows], [(3, [])])

    def test_missing_fields_fail(self):
        rows = self.rows("missing.md")
        self.assertEqual([(r["line"], problems(r)) for r in rows], [
            (3, ["missing creator"]), (4, ["missing format"]),
            (5, ["missing title"]), (6, ["url is not https"])])


def main():
    if "--self-test" in sys.argv:
        result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(SelfTest))
        return 0 if result.wasSuccessful() else 1
    rows = [r for r in parse(LIST.read_text(encoding="utf-8")) if r["title"] in TITLES]
    bad = len(rows) != len(TITLES)
    print("selected entries found: %d/%d" % (len(rows), len(TITLES)))
    for row in rows:
        issues = problems(row)
        bad = bad or bool(issues)
        print("line %d | %s | %s | %s | %s" % (row["line"], row["title"], row["creator"], row["format"],
                                               "; ".join(issues) or "ok"))
    if "--live" in sys.argv:
        bad = not live(rows) or bad
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
