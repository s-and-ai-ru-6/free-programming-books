#!/usr/bin/env python3
"""Check the English book catalogue pointers and the first three linked resources."""

import argparse
from itertools import islice
from pathlib import Path
import re
import sys
from typing import NamedTuple
import unittest
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
BOOKS = HERE.parents[1] / "books"
FIXTURES = HERE / "fixtures/r10-t038"
ENGLISH_INDEX = "free-programming-books-en.md"
LANGUAGE_LIST = "free-programming-books-langs.md"
SUBJECT_LIST = "free-programming-books-subjects.md"
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
LINK_TEXT = r"(?:\\.|[^\\\]])+"
LINK_TARGET = r"(?:\\.|[^()\\\s]|\([^()\s]*\))+"
BULLET = re.compile(
    rf"\* \[(?P<title>{LINK_TEXT})\]\((?P<url>{LINK_TARGET})\)"
    r"(?P<metadata>(?: - \S[^()]*?)?(?: \([^()]+\))*)"
)


class Section(NamedTuple):
    title: str
    count: int
    targets: tuple = ()


INDEX_SECTIONS = (
    Section("Index", 1, ("#all",)),
    Section("All", 2, (LANGUAGE_LIST, SUBJECT_LIST)),
)
LANGUAGE_SECTIONS = (
    Section("Index", 2, ("#abap", "#ada")),
    Section("ABAP", 2),
    Section("Ada", 1),
)


def external_url(url):
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme in {"http", "https"} and bool(parts.hostname)


def check_sections(source, sections):
    """Check the specified leading bullets, retaining their original line numbers."""
    lines = source.splitlines()
    headings = [(number, heading) for number, line in enumerate(lines, 1)
                if (heading := HEADING.fullmatch(line))]
    entries, errors = [], []
    previous_heading = 0
    for section in sections:
        matches = [index for index, (_, heading) in enumerate(headings)
                   if heading[2] == section.title]
        if not matches:
            errors.append(f"missing level-three heading: {section.title}")
            continue

        index = matches[0]
        heading_line, heading = headings[index]
        for duplicate in matches[1:]:
            errors.append(f"line {headings[duplicate][0]}: duplicate heading {section.title}")
        if heading[1] != "###":
            errors.append(f"line {heading_line}: {section.title} must be a level-three heading (###)")
        if heading_line < previous_heading:
            errors.append(f"line {heading_line}: heading {section.title} is out of order")
        previous_heading = heading_line

        before = lines[:heading_line - 1]
        previous_content = next((i for i, line in enumerate(reversed(before)) if line.strip()), None)
        if previous_content is not None and previous_content != 2:
            errors.append(f"line {heading_line}: expected two blank lines before {section.title}")

        next_heading = headings[index + 1][0] if index + 1 < len(headings) else len(lines) + 1
        candidates = ((number, lines[number - 1]) for number in range(heading_line + 1, next_heading)
                      if lines[number - 1].strip())
        rows = list(islice(candidates, section.count))
        if len(rows) != section.count:
            errors.append(f"line {heading_line}: expected {section.count} selected row(s) under {section.title}")

        previous_title = None
        for offset, (number, row) in enumerate(rows):
            if offset == 0 and number != heading_line + 2:
                errors.append(f"line {number}: expected one blank line after {section.title}")
            elif offset > 0 and number != rows[offset - 1][0] + 1:
                errors.append(f"line {number}: expected consecutive bullets under {section.title}")

            entry = BULLET.fullmatch(row)
            if not entry:
                errors.append(f"line {number}: malformed Markdown resource bullet under {section.title}")
                continue

            title, url, metadata = entry.groups()
            if section.targets:
                if url != section.targets[offset] or metadata:
                    errors.append(f"line {number}: expected a plain link to {section.targets[offset]}")
            elif not external_url(url):
                errors.append(f"line {number}: expected an absolute HTTP or HTTPS resource URL")

            if previous_title is not None and title.casefold() < previous_title.casefold():
                errors.append(f"line {number}: {title!r} sorts before {previous_title!r} in {section.title}")
            previous_title = title
            entries.append(f"line {number}: [{section.title}] {title} — {url}")
    return entries, errors


def check_index(source):
    entries, errors = check_sections(source, INDEX_SECTIONS)
    for number, line in enumerate(source.splitlines(), 1):
        entry = BULLET.fullmatch(line)
        if entry and external_url(entry["url"]):
            errors.append(f"line {number}: direct resource found; reassess the linked-catalogue scope")
    return entries, errors


class FixtureTests(unittest.TestCase):
    def test_historical_index_pointers(self):
        entries, errors = check_index((FIXTURES / "index.md").read_text(encoding="utf-8"))
        self.assertEqual(errors, [])
        self.assertEqual(entries, [
            "line 3: [Index] All — #all",
            f"line 8: [All] English, By Programming Language — {LANGUAGE_LIST}",
            f"line 9: [All] English, By Subject — {SUBJECT_LIST}",
        ])

    def test_valid_unicode_and_markdown_links(self):
        source = (FIXTURES / "valid.md").read_text(encoding="utf-8")
        entries, errors = check_sections(source, LANGUAGE_SECTIONS)
        self.assertEqual(errors, [])
        self.assertEqual(entries[2:], [
            "line 9: [ABAP] Écrire ABAP — https://example.org/%C3%89crire_(ABAP)?lang=fr#qui",
            "line 10: [ABAP] 日本語の ABAP — https://example.org/%E6%97%A5%E6%9C%AC",
            "line 15: [Ada] A Guide to Ada — https://example.org/ada.pdf",
        ])

    def test_malformed_heading_order_spacing_and_link(self):
        source = (FIXTURES / "malformed.md").read_text(encoding="utf-8")
        _, errors = check_sections(source, LANGUAGE_SECTIONS)
        self.assertEqual(errors, [
            "line 7: ABAP must be a level-three heading (###)",
            "line 11: expected consecutive bullets under ABAP",
            "line 11: 'One two' sorts before 'Onetwo' in ABAP",
            "line 16: malformed Markdown resource bullet under Ada",
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run the offline fixtures")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(FixtureTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1

    files = ((ENGLISH_INDEX, check_index),
             (LANGUAGE_LIST, lambda source: check_sections(source, LANGUAGE_SECTIONS)))
    for filename, check in files:
        path = BOOKS / filename
        try:
            entries, errors = check(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            return 2

        print(f"books/{filename}")
        for entry in entries:
            print(entry)
        for error in errors:
            print(error)
        print(f"{len(errors)} error(s)")
        if errors:
            return 1
        if filename == ENGLISH_INDEX:
            print("0 direct resource bullets; checking the first linked catalogue.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
