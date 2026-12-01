#!/usr/bin/env python3
"""R10-T052: Scoped redirect verification checker for books/free-programming-books-ru.md.

Student: Ayush Dangi (2601010088)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = REPO_ROOT / "books" / "free-programming-books-ru.md"
DEFAULT_SECTION = "### 0 - Language Agnostic"
DEFAULT_FIXTURE = REPO_ROOT / "work" / "R10-T052" / "fixtures" / "redirect-cases.json"

SELECTED_URLS = {
    "https://mkurnosov.net/files/dsa-book-2020.pdf": "Введение в методы машинной обработки данных",
    "https://github.com/Cultus-Tenebrae/Markdown-documentation/releases/latest": "Документация по Markdown: Спецификация стандарта языка текстовой разметки",
    "https://vseloved.github.io/pdf/os-ru.pdf": "Операционные системы",
}

LINK_RE = re.compile(r"^\*\s+\[([^\]]+)\]\((https?://[^)\s]+)\)")


@dataclass
class SourceEntry:
    line_number: int
    section: str
    title: str
    url: str


@dataclass
class RedirectHop:
    url: str
    status: int | str
    location: str | None = None


@dataclass
class CheckResult:
    title: str
    url: str
    line_number: int | None
    classification: str
    final_url: str | None
    hops: list[RedirectHop]
    recommendation: str
    observation_date: str


def parse_scoped_entries(
    markdown_path: Path,
    section_heading: str = DEFAULT_SECTION,
    selected_urls: dict[str, str] | None = None,
) -> list[SourceEntry]:
    """Parse entries from the target section, retaining 1-based source line numbers."""
    in_section = False
    entries: list[SourceEntry] = []
    target_urls = selected_urls if selected_urls is not None else SELECTED_URLS

    for idx, raw_line in enumerate(markdown_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("### "):
            if stripped == section_heading:
                in_section = True
                continue
            if in_section:
                break
        if not in_section:
            continue

        match = LINK_RE.match(stripped)
        if not match:
            continue
        title, url = match.group(1), match.group(2)
        if not target_urls or url in target_urls:
            entries.append(
                SourceEntry(
                    line_number=idx,
                    section=section_heading,
                    title=title,
                    url=url,
                )
            )
    return entries


def _looks_like_login_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    path_lower = parsed.path.lower()
    return any(tok in path_lower for tok in ("/login", "/signin", "/sign-in", "/auth", "/sso"))


def classify_redirect_chain(
    start_url: str,
    fetcher: Callable[[str], tuple[int | str, str | None]],
    max_redirects: int = 5,
    line_number: int | None = None,
    title: str = "",
    observation_date: str | None = None,
) -> CheckResult:
    """Resolve a redirect chain within a bounded budget and classify the outcome."""
    obs_date = observation_date or dt.date.today().isoformat()
    visited: set[str] = set()
    hops: list[RedirectHop] = []
    current = start_url
    classification = "transient_failure"
    final_url: str | None = None

    for _ in range(max_redirects + 1):
        if current in visited:
            classification = "redirect_loop"
            break
        visited.add(current)

        status, location = fetcher(current)
        hops.append(RedirectHop(url=current, status=status, location=location))

        if isinstance(status, str):
            classification = "transient_failure"
            break

        if status == 200:
            final_url = current
            if len(hops) == 1:
                classification = "direct_ok"
            elif _looks_like_login_url(current):
                classification = "login_wall"
            else:
                classification = "moved_resource"
            break

        if status in (301, 302, 303, 307, 308) and location:
            next_url = urllib.parse.urljoin(current, location)
            if _looks_like_login_url(next_url):
                classification = "login_wall"
                final_url = next_url
                break
            if next_url in visited:
                classification = "redirect_loop"
                break
            current = next_url
            continue

        if status in (401, 403):
            classification = "login_wall"
            final_url = current
            break

        if status in (404, 410):
            classification = "not_found"
            final_url = current
            break

        if status == 429 or 500 <= status <= 599:
            classification = "transient_failure"
            break

        classification = "transient_failure"
        break
    else:
        classification = "redirect_loop"

    if classification == "direct_ok":
        recommendation = "Keep entry as-is (HTTP 200 OK)."
    elif classification == "moved_resource":
        recommendation = (
            f"Verify in browser before editing; final URL is {final_url} "
            f"(observed {obs_date}). Do not auto-replace dynamic /releases/latest links."
        )
    elif classification == "redirect_loop":
        recommendation = "Flag for manual browser check; do not remove without manual confirmation."
    elif classification == "login_wall":
        recommendation = "Flag for manual free-access check (possible login wall)."
    elif classification == "not_found":
        recommendation = "Verify manually in browser before proposing removal."
    else:
        recommendation = "Transient failure/timeout; do not remove link based on a single automated failure."

    return CheckResult(
        title=title,
        url=start_url,
        line_number=line_number,
        classification=classification,
        final_url=final_url,
        hops=hops,
        recommendation=recommendation,
        observation_date=obs_date,
    )


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def make_live_fetcher(timeout: float = 8.0) -> Callable[[str], tuple[int | str, str | None]]:
    opener = urllib.request.build_opener(_NoRedirectHandler())

    def _fetch(url: str) -> tuple[int | str, str | None]:
        req = urllib.request.Request(
            url,
            method="HEAD",
            headers={"User-Agent": "s-and-ai-course-check/1.0"},
        )
        try:
            resp = opener.open(req, timeout=timeout)
            return resp.status, None
        except urllib.error.HTTPError as err:
            return err.code, err.headers.get("Location")
        except Exception as err:
            return f"error:{type(err).__name__}", None

    return _fetch


def make_fixture_fetcher(responses: dict[str, dict]) -> Callable[[str], tuple[int | str, str | None]]:
    def _fetch(url: str) -> tuple[int | str, str | None]:
        item = responses.get(url)
        if item is None:
            return "error:MissingFixture", None
        return item["status"], item.get("location")

    return _fetch


def run_self_test(source_path: Path, fixture_path: Path) -> int:
    entries = parse_scoped_entries(source_path)
    found_urls = {e.url for e in entries}
    missing = set(SELECTED_URLS) - found_urls
    if missing:
        print(f"FAIL: Missing selected entries in {source_path}: {sorted(missing)}", file=sys.stderr)
        return 1

    for entry in entries:
        if entry.line_number <= 0:
            print(f"FAIL: Invalid line number for {entry.url}", file=sys.stderr)
            return 1

    fixture_data = json.loads(fixture_path.read_text(encoding="utf-8"))
    cases = fixture_data.get("cases", [])
    if not cases:
        print("FAIL: No fixture cases found.", file=sys.stderr)
        return 1

    failures = 0
    for case in cases:
        fetcher = make_fixture_fetcher(case["responses"])
        res = classify_redirect_chain(
            start_url=case["start_url"],
            fetcher=fetcher,
            max_redirects=case.get("max_redirects", 5),
            title=case["name"],
            observation_date=fixture_data.get("observation_date", "2026-12-01"),
        )
        expected = case["expected_classification"]
        status_ok = res.classification == expected
        if "expected_final_url" in case and res.final_url != case["expected_final_url"]:
            status_ok = False
        mark = "PASS" if status_ok else "FAIL"
        print(f"[{mark}] {case['name']}: got={res.classification} expected={expected} final={res.final_url}")
        if not status_ok:
            failures += 1

    print(f"Scoped entries matched: {len(entries)}/{len(SELECTED_URLS)}")
    for e in entries:
        print(f"  - L{e.line_number}: {e.title} ({e.url})")

    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R10-T052 redirect verification checker")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture and parser assertions")
    parser.add_argument("--live", action="store_true", help="Run bounded live check on the 3 selected entries")
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--max-redirects", type=int, default=5)
    args = parser.parse_args()

    if args.self_test:
        return run_self_test(args.source, args.fixtures)

    entries = parse_scoped_entries(args.source)
    if args.live:
        fetcher = make_live_fetcher(timeout=args.timeout)
        results = [
            asdict(
                classify_redirect_chain(
                    start_url=e.url,
                    fetcher=fetcher,
                    max_redirects=args.max_redirects,
                    line_number=e.line_number,
                    title=e.title,
                )
            )
            for e in entries
        ]
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0

    print(json.dumps([asdict(e) for e in entries], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
