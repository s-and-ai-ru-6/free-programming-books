#!/usr/bin/env python3
"""Conservative duplicate URL checker for the Danish programming-books list."""

import argparse
import re
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FILE = ROOT / "books" / "free-programming-books-da.md"

LINK_RE = re.compile(r'\]\((https?://[^)\s]+)\)')


def normalize_url(url):
    """Normalize only safe, unreserved percent-encoding differences."""
    parts = urlsplit(url)
    path = re.sub(
        r'%([0-9a-fA-F]{2})',
        lambda match: (
            chr(int(match.group(1), 16))
            if chr(int(match.group(1), 16)).isalnum()
            or chr(int(match.group(1), 16)) in "-._~"
            else match.group(0).upper()
        ),
        parts.path,
    )
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        path,
        parts.query,
        parts.fragment,
    ))


def extract_links(path):
    """Return URL records with their original source line numbers."""
    records = []
    with path.open("r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            for match in LINK_RE.finditer(line):
                records.append({
                    "line": line_number,
                    "url": match.group(1),
                    "text": line.strip(),
                })
    return records


def find_groups(records, key_function):
    groups = defaultdict(list)
    for record in records:
        groups[key_function(record["url"])].append(record)
    return {
        key: items for key, items in groups.items()
        if len(items) > 1
    }


def report(path):
    records = extract_links(path)
    exact = find_groups(records, lambda url: url)
    normalized = find_groups(records, normalize_url)

    print("R10-T033 Duplicate URL Report")
    resolved_path = path.resolve()
    try:
        display_path = resolved_path.relative_to(ROOT)
    except ValueError:
        display_path = resolved_path
    print("File: {}".format(display_path))
    print("URLs scanned: {}".format(len(records)))
    print()

    print("EXACT DUPLICATES")
    if not exact:
        print("  None found.")
    for url, items in sorted(exact.items()):
        print("  URL: {}".format(url))
        for item in items:
            print("    Line {}: {}".format(item["line"], item["text"]))

    print()
    print("CONSERVATIVE NORMALIZATION MATCHES")
    found_normalized = False
    for key, items in sorted(normalized.items()):
        original_urls = {item["url"] for item in items}
        if len(original_urls) > 1:
            found_normalized = True
            print("  Normalized URL: {}".format(key))
            for item in items:
                print("    Line {}: {}".format(item["line"], item["url"]))
    if not found_normalized:
        print("  None found.")

    print()
    print("Review every candidate manually before changing catalogue entries.")
    print("No URLs have been removed or modified.")


class DuplicateCheckerTests(unittest.TestCase):

    def test_exact_duplicates(self):
        records = [
            {"line": 1, "url": "https://example.com/book"},
            {"line": 2, "url": "https://example.com/book"},
        ]
        self.assertEqual(len(find_groups(records, lambda url: url)), 1)

    def test_safe_normalization(self):
        self.assertEqual(
            normalize_url("https://example.com/%7Euser"),
            normalize_url("https://EXAMPLE.com/~user"),
        )

    def test_query_parameters_remain_distinct(self):
        self.assertNotEqual(
            normalize_url("https://example.com/book?a=1"),
            normalize_url("https://example.com/book?a=2"),
        )

    def test_meaningful_fragments_remain_distinct(self):
        self.assertNotEqual(
            normalize_url("https://example.com/book#chapter1"),
            normalize_url("https://example.com/book#chapter2"),
        )

    def test_different_paths_remain_distinct(self):
        self.assertNotEqual(
            normalize_url("https://example.com/book/a"),
            normalize_url("https://example.com/book/b"),
        )

    def test_normalization_preserves_reserved_encoding(self):
        self.assertEqual(
            normalize_url("https://example.com/a%2fb"),
            normalize_url("https://example.com/a%2Fb"),
        )


def main():
    parser = argparse.ArgumentParser(
        description="Find duplicate URLs in the Danish book list."
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_FILE,
        help="Markdown file to scan (defaults to the Danish catalogue).",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run offline tests without making network requests.",
    )
    args = parser.parse_args()

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(
            DuplicateCheckerTests
        )
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)

    if not args.file.is_file():
        print("ERROR: File not found: {}".format(args.file), file=sys.stderr)
        sys.exit(2)

    report(args.file)


if __name__ == "__main__":
    main()
