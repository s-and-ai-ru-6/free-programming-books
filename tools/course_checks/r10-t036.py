#!/usr/bin/env python3
"""Validate the assigned Turkish book rows using local Markdown only."""

import argparse
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
CATALOGUE = Path("books/free-programming-books-tr.md")
FIXTURES = HERE / "fixtures/r10-t036"
SECTION = "### Algoritma ve Veri Yapıları"
QUESTION_BANK = "Algoritma ve Programlama Soru Bankası"
LECTURE_NOTES = "Algoritma ve Programlamaya Giriş Ders Notları"
AUTHOR = "İbrahim Küçükkoç"
BOOKS = {QUESTION_BANK: None, LECTURE_NOTES: AUTHOR}

HEADING = re.compile(r"^#{1,3}\s+")
BOOK_LABEL = re.compile(r"^\* \[([^\]]+)\]")
PDF_ENTRY = re.compile(r"\* \[[^\]]+\]\((?P<url>[^)]*)\)(?: - (?P<credit>.+?))? \(PDF\)")
AUTHOR_LINK = re.compile(r"\[(?P<name>[^\]]+)\]\((?P<url>[^)]*)\)")
INVALID_URL_CHARACTERS = re.compile(r"[\s\x00-\x1f\x7f<>()\\]|%(?![0-9a-fA-F]{2})")


def valid_url(url):
    if INVALID_URL_CHARACTERS.search(url):
        return False
    try:
        parts = urlsplit(url)
        return parts.scheme in {"http", "https"} and bool(parts.hostname)
    except ValueError:
        return False


def check_book(line, number, title):
    entry = PDF_ENTRY.fullmatch(line)
    if not entry:
        return [f"line {number}: {title}: malformed Markdown PDF entry"], 1

    credit = entry["credit"] or ""
    author = AUTHOR_LINK.fullmatch(credit)
    expected_author = BOOKS[title]
    problems = []
    if not valid_url(entry["url"]):
        problems.append(f"invalid book URL {entry['url']!r}")
    if expected_author and (not author or author["name"] != expected_author):
        problems.append(f"expected linked credit for {expected_author}")
    elif credit.startswith("[") and (not author or not valid_url(author["url"])):
        problems.append("invalid author URL")
    if problems:
        return [f"line {number}: {title}: {problem}" for problem in problems], len(problems)

    report = [f"line {number}: OK {title} (PDF) {entry['url']}"]
    if author:
        report.append(f"line {number}: OK linked author {author['name']} {author['url']}")
    return report, 0


def check(source):
    """Return the report and error count using original one-based line numbers."""
    report = []
    errors = 0
    in_section = False
    seen = set()
    for number, line in enumerate(source.splitlines(), 1):
        if HEADING.match(line):
            if in_section:
                break
            in_section = line == SECTION
            continue
        label = BOOK_LABEL.match(line) if in_section else None
        if not label or label[1] not in BOOKS:
            continue

        title = label[1]
        if title in seen:
            report.append(f"line {number}: duplicate selected title {title}")
            errors += 1
        seen.add(title)
        findings, book_errors = check_book(line, number, title)
        report.extend(findings)
        errors += book_errors

    for title in BOOKS:
        if title not in seen:
            report.append(f"missing selected title in {SECTION[4:]}: {title}")
            errors += 1
    return report, errors


class FixtureTests(unittest.TestCase):
    def test_valid_catalogue_rows(self):
        source = (FIXTURES / "valid.md").read_text(encoding="utf-8")
        expected = [
            f"line 5: OK {QUESTION_BANK} (PDF) https://ia601404.us.archive.org/34/items/"
            "algoritma-ve-programlama-soru-bankasi/algoritma-ve-programlama-soru-bankas%C4%B1.pdf",
            f"line 6: OK {LECTURE_NOTES} (PDF) https://ia601404.us.archive.org/12/items/"
            "algoritma-ve-programlamaya-giris-ders-notlari/"
            "Algoritma%20ve%20Programlamaya%20Giri%C5%9F%20Ders%20Notlar%C4%B1.pdf",
            f"line 6: OK linked author {AUTHOR} http://ikucukkoc.baun.edu.tr",
        ]
        self.assertEqual(check(source), (expected, 0))

    def test_malformed_rows(self):
        source = (FIXTURES / "malformed.md").read_text(encoding="utf-8")
        self.assertEqual(check(source), ([
            f"line 3: {QUESTION_BANK}: malformed Markdown PDF entry",
            f"line 4: {LECTURE_NOTES}: invalid book URL 'https://example.org/notes%ZZ.pdf'",
            f"line 4: {LECTURE_NOTES}: expected linked credit for {AUTHOR}",
        ], 3))

    def test_unusual_url_characters_are_preserved(self):
        source = (FIXTURES / "url-characters.md").read_text(encoding="utf-8")
        self.assertEqual(check(source), ([
            f"line 3: OK {QUESTION_BANK} (PDF) https://example.org/Soru%20Bankas%C4%B1%28v2%29.pdf",
            f"line 4: OK {LECTURE_NOTES} (PDF) https://example.org/Giri%C5%9F.pdf?lang=tr&tag=A+B#page=3",
            f"line 4: OK linked author {AUTHOR} https://ikucukkoc.baun.edu.tr",
        ], 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run the offline fixtures")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(FixtureTests)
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
