#!/usr/bin/env python3
"""Check the category placement of the three Telugu courses in issue #21."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import unittest


HERE = Path(__file__).resolve().parent
CATALOGUE = HERE.parents[1] / "courses/free-courses-te.md"
FIXTURES = HERE / "fixtures/r10-t034"
EXPECTED_CATEGORY = {
    "https://www.youtube.com/watch?v=7ZLKpN8vXLo": "Android",
    "https://www.youtube.com/playlist?list=PLeCpoxUq3EhmgHp7KI-Ih3X2PcNYRtC5y": "Android",
    "https://www.youtube.com/watch?v=9MxS8oNlnMM": "Angular",
}
TARGET_HEADINGS = {category.casefold() for category in EXPECTED_CATEGORY.values()}
HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)(?:\s+#+)?\s*$")
RESOURCE = re.compile(r"^\s{0,3}[*+-]\s+\[(?:\\.|[^\]\\])*\]\((https?://[^\s)]+)\)")


def check(source):
    """Return the line-numbered report and the number of placement errors."""
    report = []
    errors = 0
    headings = {}
    seen = Counter()
    category = None
    for line_number, line in enumerate(source.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            marks, name = heading.groups()
            if len(marks) <= 3:
                category = name if len(marks) == 3 else None
            key = name.casefold()
            if len(marks) == 3 and key in TARGET_HEADINGS:
                first_line = headings.setdefault(key, line_number)
                if first_line != line_number:
                    errors += 1
                    report.append(
                        f"line {line_number}: repeated heading {name} (first at line {first_line})"
                    )
            continue

        resource = RESOURCE.match(line)
        if not resource or resource[1] not in EXPECTED_CATEGORY:
            continue

        url = resource[1]
        expected = EXPECTED_CATEGORY[url]
        seen[url] += 1
        if seen[url] > 1:
            errors += 1
            report.append(f"line {line_number}: repeated selected entry {url}")
        if category != expected:
            errors += 1
            actual = category or "no level-three category"
            report.append(f"line {line_number}: misplaced {url} (found {actual}, expected {expected})")
        else:
            report.append(f"line {line_number}: OK {expected} {url}")

    for url in EXPECTED_CATEGORY:
        if url in seen:
            continue
        errors += 1
        report.append(f"missing selected entry: {url}")
    return report, errors


class PlacementTests(unittest.TestCase):
    def test_valid_categories(self):
        report, errors = check((FIXTURES / "valid.md").read_text(encoding="utf-8"))
        android, playlist, angular = EXPECTED_CATEGORY
        self.assertEqual(errors, 0)
        self.assertEqual(report, [
            f"line 8: OK Android {android}",
            f"line 9: OK Android {playlist}",
            f"line 14: OK Angular {angular}",
        ])

    def test_misplaced_entry_and_repeated_heading(self):
        report, errors = check((FIXTURES / "invalid.md").read_text(encoding="utf-8"))
        android, playlist, angular = EXPECTED_CATEGORY
        self.assertEqual(errors, 2)
        self.assertEqual(report, [
            f"line 3: OK Android {android}",
            f"line 7: misplaced {playlist} (found Angular, expected Android)",
            f"line 8: OK Angular {angular}",
            "line 10: repeated heading Android (first at line 1)",
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run the offline fixtures")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PlacementTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    try:
        report, errors = check(CATALOGUE.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        print(f"{CATALOGUE}: {error}", file=sys.stderr)
        return 2

    print("courses/free-courses-te.md")
    print(*report, sep="\n")
    print(f"{errors} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
