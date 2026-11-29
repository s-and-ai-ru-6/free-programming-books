#!/usr/bin/env python3
"""Find exact and conservative URL duplicates for three assigned Czech entries."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "books/free-programming-books-cs.md"
SELECTED = {
    "Bash očima Bohdana Milara",
    "Systémové programování v jazyce C#",
    "Moderní programování objektových aplikací v C++",
}
LINK = re.compile(r"^\s*\*\s+\[(?P<title>[^\]]+)\]\((?P<url>https?://[^\s)]+)\)")


def normalized(url: str) -> str:
    """Normalize only host case, default ports, and a terminal slash.

    Scheme, query string, fragment, path case, and all other path bytes are kept.
    """
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    try:
        port = parts.port
    except ValueError:
        return url
    if port is not None and not ((parts.scheme.lower() == "http" and port == 80) or
                                 (parts.scheme.lower() == "https" and port == 443)):
        host = f"{host}:{port}"
    netloc = host
    if parts.username or parts.password:
        auth = parts.username or ""
        if parts.password:
            auth += ":" + parts.password
        netloc = auth + "@" + netloc
    path = parts.path
    if path.endswith("/") and path != "/":
        path = path[:-1]
    return urlunsplit((parts.scheme.lower(), netloc, path, parts.query, parts.fragment))


def read_entries(text: str, selected_only: bool = True) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for line_number, line in enumerate(text.splitlines(), 1):
        match = LINK.match(line)
        if not match:
            continue
        title = match.group("title")
        if selected_only and title not in SELECTED:
            continue
        entries.append({"title": title, "url": match.group("url"), "line": line_number})
    return entries


def duplicate_groups(entries: list[dict[str, object]]) -> tuple[list[list[dict[str, object]]], list[list[dict[str, object]]]]:
    exact: dict[str, list[dict[str, object]]] = defaultdict(list)
    canonical: dict[str, list[dict[str, object]]] = defaultdict(list)
    for entry in entries:
        url = str(entry["url"])
        exact[url].append(entry)
        canonical[normalized(url)].append(entry)
    exact_groups = [group for group in exact.values() if len(group) > 1]
    norm_groups = [group for group in canonical.values() if len(group) > 1 and len({e["url"] for e in group}) > 1]
    return exact_groups, norm_groups


def describe(label: str, groups: list[list[dict[str, object]]]) -> None:
    if not groups:
        print(f"{label}: none")
        return
    for group in groups:
        print(f"{label}:")
        for entry in group:
            print(f"  line {entry['line']}: {entry['title']} — {entry['url']}")


def run_self_test() -> bool:
    fixtures = Path(__file__).with_name("fixtures")
    text = (fixtures / "r10-t023-self-test.md").read_text(encoding="utf-8")
    entries = read_entries(text, selected_only=False)
    exact, normalized_groups = duplicate_groups(entries)
    checks = {
        "same URL is found exactly": any(len(g) == 2 and g[0]["url"] == g[1]["url"] for g in exact),
        "host case/default port/trailing slash normalize": any({e["url"] for e in g} == {
            "https://Example.org:443/book/", "https://example.org/book"} for g in normalized_groups),
        "different fragments remain distinct": not any({e["url"] for e in g} == {
            "https://example.org/ref#one", "https://example.org/ref#two"} for g in normalized_groups),
        "query-dependent resources remain distinct": not any({e["url"] for e in g} == {
            "https://example.org/book?edition=1", "https://example.org/book?edition=2"} for g in normalized_groups),
        "line numbers are retained": all(isinstance(e["line"], int) and e["line"] > 0 for e in entries),
    }
    failed = False
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'} {name}")
        failed |= not passed
    if failed:
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run offline fixture assertions")
    parser.add_argument("--file", type=Path, default=CATALOGUE, help="catalogue markdown file")
    args = parser.parse_args()
    if args.self_test:
        return 0 if run_self_test() else 1
    try:
        entries = read_entries(args.file.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    print(f"Scanned {len(entries)} assigned entries in {args.file}")
    exact, normalized_groups = duplicate_groups(entries)
    describe("Exact duplicate URL", exact)
    describe("Conservative normalization match; review manually", normalized_groups)
    if not exact and not normalized_groups:
        print("No duplicate candidates. No catalogue entries were removed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
