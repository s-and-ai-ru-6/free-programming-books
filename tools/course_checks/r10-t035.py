#!/usr/bin/env python3
"""Check the two podcast entries assigned in issue #22."""

import argparse
from pathlib import Path
import re
import sys
import unittest


HERE = Path(__file__).resolve().parent
CATALOGUE = Path("casts/free-podcasts-screencasts-nl.md")
FIXTURES = HERE / "fixtures/r10-t035"
CODEKLETS_URL = "https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu"
TDS_URL = "https://open.spotify.com/show/63diy2DtpHzQfeNVxAPZgU"
CODEKLETS_FIELDS = {
    "title": "CodeKlets",
    "URL": CODEKLETS_URL,
    "creator credit": "Ivo, Kishen, Saber, Pauline, Bernard, Johnny & Wouter",
    "format": "podcast",
}
HEADING = re.compile(r"^ {0,3}(#{1,3})\s+(.+?)(?:\s+#+)?\s*$")
ENTRY = re.compile(r"^ {0,3}[*+-]\s+\[([^\]]*)\](?:\(([^)]*)\))?(.*)$")
FORMAT = re.compile(r"\s*\(([^()]*)\)\s*$")


def check(source):
    """Return line-numbered findings and the number of errors."""
    report = []
    errors = 0
    in_podcasts = False
    codeklets_line = None
    for number, line in enumerate(source.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            if in_podcasts:
                break
            in_podcasts = heading.groups() == ("###", "Podcasts")
            continue
        if not in_podcasts:
            continue

        entry = ENTRY.match(line)
        if not entry:
            continue
        title, url, suffix = (value.strip() if value else "" for value in entry.groups())
        show_url = url.partition("?")[0]
        if show_url == TDS_URL or title.casefold() in {"tds team", "towards data science"}:
            report.append(f"line {number}: Towards Data Science belongs in the English catalogue")
            errors += 1
            continue
        if show_url != CODEKLETS_URL and title.casefold() not in {"codeklets", "code klets"}:
            continue

        if codeklets_line is not None:
            report.append(f"line {number}: duplicate CodeKlets entry (first at line {codeklets_line})")
            errors += 1
        else:
            codeklets_line = number

        format_match = FORMAT.search(suffix)
        credit = suffix[:format_match.start()].strip() if format_match else suffix
        actual = {
            "title": title,
            "URL": url,
            "creator credit": credit[2:].strip() if credit.startswith("- ") else "",
            "format": format_match[1].strip() if format_match else "",
        }
        field_errors = []
        for field, expected in CODEKLETS_FIELDS.items():
            if not actual[field]:
                field_errors.append(f"line {number}: CodeKlets missing {field}")
            elif actual[field] != expected:
                field_errors.append(
                    f"line {number}: CodeKlets {field} is {actual[field]!r}, expected {expected!r}"
                )
        report.extend(field_errors or [f"line {number}: OK CodeKlets title, URL, creator credit and format"])
        errors += len(field_errors)

    if codeklets_line is None:
        report.append("missing CodeKlets entry in the Podcasts section")
        errors += 1
    return report, errors


class MetadataTests(unittest.TestCase):
    def test_valid_metadata(self):
        source = (FIXTURES / "valid.md").read_text(encoding="utf-8")
        self.assertEqual(check(source), (["line 3: OK CodeKlets title, URL, creator credit and format"], 0))

    def test_missing_creator_credit(self):
        source = (FIXTURES / "missing-creator.md").read_text(encoding="utf-8")
        self.assertEqual(check(source), (["line 3: CodeKlets missing creator credit"], 1))

    def test_english_podcast_in_dutch_section(self):
        source = (FIXTURES / "english-in-dutch.md").read_text(encoding="utf-8")
        self.assertEqual(check(source), ([
            "line 3: OK CodeKlets title, URL, creator credit and format",
            "line 4: Towards Data Science belongs in the English catalogue",
        ], 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run the offline fixtures")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(MetadataTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1

    path = HERE.parents[1] / CATALOGUE
    try:
        report, errors = check(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        print(f"{path}: {error}", file=sys.stderr)
        return 2

    print(CATALOGUE)
    print(*report, sep="\n")
    print(f"{errors} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
