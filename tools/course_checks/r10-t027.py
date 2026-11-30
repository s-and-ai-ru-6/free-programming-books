#!/usr/bin/env python3
"""Classify availability results for three assigned Persian podcast links."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import socket
import sys
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "casts/free-podcasts-screencasts-fa_IR.md"
EXPECTED = {
    "پادکست کافه برنامه نویس": ("Programming News", "https://anchor.fm/codemy"),
    "راکت کست": ("Programming News", "https://roocket.ir/podcast/"),
    "پارس کلیک": ("Technology", "https://anchor.fm/parsclick/"),
}
HEADING = re.compile(r"^\s*###\s+(.+?)\s*$")
ENTRY = re.compile(r"^\s*\*\s+\[(?P<title>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)")
Requester = Callable[[str, str, float], int]


def classify_status(status: int, manually_confirmed: bool = False) -> dict[str, object]:
    if 200 <= status < 400:
        label = "success"
    elif status == 404 or status == 410:
        label = "missing_resource"
    elif status == 403:
        label = "forbidden"
    elif status == 429:
        label = "rate_limited"
    elif 500 <= status < 600:
        label = "server_error"
    else:
        label = "http_error"
    return {
        "classification": label,
        "status": status,
        "manual_confirmation_required": label == "missing_resource",
        "removal_recommended": label == "missing_resource" and manually_confirmed,
    }


def classify_exception(error: BaseException) -> dict[str, object]:
    if isinstance(error, (TimeoutError, socket.timeout)):
        label = "timeout"
    elif isinstance(error, socket.gaierror):
        label = "dns_failure"
    elif isinstance(error, URLError):
        reason = error.reason
        if isinstance(reason, (TimeoutError, socket.timeout)):
            label = "timeout"
        elif isinstance(reason, socket.gaierror):
            label = "dns_failure"
        else:
            label = "network_error"
    else:
        label = "network_error"
    return {
        "classification": label,
        "status": None,
        "manual_confirmation_required": False,
        "removal_recommended": False,
        "detail": str(error),
    }


def probe_url(url: str, request_fn: Requester, timeout: float = 5.0) -> dict[str, object]:
    """Try HEAD and retry with GET only when the server rejects HEAD."""
    methods: list[str] = []
    for method in ("HEAD", "GET"):
        methods.append(method)
        try:
            status = request_fn(method, url, timeout)
        except HTTPError as error:
            status = error.code
        except (TimeoutError, socket.timeout, socket.gaierror, URLError, OSError) as error:
            result = classify_exception(error)
            result.update({"url": url, "methods": methods})
            return result
        if method == "HEAD" and status in (405, 501):
            continue
        result = classify_status(status)
        result.update({"url": url, "methods": methods})
        return result
    result = classify_status(501)
    result.update({"url": url, "methods": methods})
    return result


def request_status(method: str, url: str, timeout: float) -> int:
    request = Request(url, method=method, headers={"User-Agent": "course-check/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.status


def parse_entries(text: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    category: str | None = None
    for line_number, line in enumerate(text.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            category = heading.group(1).strip()
            continue
        entry = ENTRY.match(line)
        if entry and entry.group("title").strip() in EXPECTED:
            title = entry.group("title").strip()
            rows.append({"title": title, "url": entry.group("url"), "category": category or "", "line": line_number})
    return rows


def validate_entries(text: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    rows = parse_entries(text)
    problems: list[dict[str, object]] = []
    by_title: dict[str, list[dict[str, object]]] = {title: [] for title in EXPECTED}
    for row in rows:
        by_title[str(row["title"])].append(row)
    for title, (category, url) in EXPECTED.items():
        matches = by_title[title]
        if not matches:
            problems.append({"kind": "missing-entry", "title": title, "line": None})
            continue
        if len(matches) > 1:
            problems.append({"kind": "duplicate-entry", "title": title, "lines": [r["line"] for r in matches]})
        for row in matches:
            if row["url"] != url:
                problems.append({"kind": "url-mismatch", "title": title, "line": row["line"], "expected": url, "actual": row["url"]})
            if row["category"] != category:
                problems.append({"kind": "category-mismatch", "title": title, "line": row["line"], "expected": category, "actual": row["category"]})
    return problems, rows


def run_self_test() -> int:
    fixture = Path(__file__).resolve().parent / "fixtures/r10-t027/entries.md"
    text = fixture.read_text(encoding="utf-8")
    parse_problems, rows = validate_entries(text)
    results: dict[str, list[int | BaseException]] = {
        "https://example.org/200": [200],
        "https://example.org/404": [404],
        "https://example.org/429": [429],
        "https://example.org/403": [403],
        "https://example.org/head-405": [405, 200],
        "https://example.org/timeout": [TimeoutError("fixture timeout")],
        "https://example.org/dns": [socket.gaierror(-2, "fixture DNS failure")],
    }

    def fake_request(method: str, url: str, timeout: float) -> int:
        value = results[url].pop(0)
        if isinstance(value, BaseException):
            raise value
        return value

    reports = {name: probe_url(url, fake_request) for name, url in (
        ("200", "https://example.org/200"), ("404", "https://example.org/404"),
        ("429", "https://example.org/429"), ("403", "https://example.org/403"),
        ("head-405", "https://example.org/head-405"), ("timeout", "https://example.org/timeout"),
        ("dns", "https://example.org/dns"),
    )}
    checks = {
        "selected source rows and categories are valid": not parse_problems and len(rows) == 3,
        "HTTP 200 is success": reports["200"]["classification"] == "success",
        "HTTP 404 is missing but never auto-recommends removal": reports["404"]["classification"] == "missing_resource" and not reports["404"]["removal_recommended"],
        "HTTP 429 is rate limited": reports["429"]["classification"] == "rate_limited",
        "HTTP 403 is forbidden": reports["403"]["classification"] == "forbidden",
        "HEAD 405 falls back to GET 200": reports["head-405"]["classification"] == "success" and reports["head-405"]["methods"] == ["HEAD", "GET"],
        "timeout is distinguished": reports["timeout"]["classification"] == "timeout",
        "DNS failure is distinguished": reports["dns"]["classification"] == "dns_failure",
        "only manually confirmed missing resources can be recommended": classify_status(404, manually_confirmed=True)["removal_recommended"] and not classify_status(429, manually_confirmed=True)["removal_recommended"],
    }
    failed = False
    for label, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'} {label}")
        failed |= not passed
    return 1 if failed else 0


def valid_timeout(value: str) -> float:
    timeout = float(value)
    if not 1 <= timeout <= 10:
        raise argparse.ArgumentTypeError("timeout must be between 1 and 10 seconds")
    return timeout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run fully offline assertions")
    parser.add_argument("--check-live", action="store_true", help="probe only the three fixed assignment URLs, serially")
    parser.add_argument("--timeout", type=valid_timeout, default=5.0, help="per-request timeout (1-10 seconds; default 5)")
    parser.add_argument("--file", type=Path, default=CATALOGUE, help="Persian podcasts Markdown file")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    try:
        text = args.file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    problems, rows = validate_entries(text)
    if args.check_live and not problems:
        for row in rows:
            report = probe_url(str(row["url"]), request_status, args.timeout)
            report.update({"title": row["title"], "line": row["line"], "category": row["category"]})
            row["availability"] = report
    else:
        for row in rows:
            row["availability"] = "not checked" if not args.check_live else "skipped: list validation failed"
    print(json.dumps({"scanned": len(rows), "entries": rows, "problems": problems}, ensure_ascii=False, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
