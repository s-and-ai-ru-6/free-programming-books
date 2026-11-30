#!/usr/bin/env python3
"""R10-T030: offline checker for the 'Java-programmering' entry
in courses/free-courses-no.md (YouTube playlist)."""
import argparse, re, sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs

TARGET_FILE = Path("courses/free-courses-no.md")
TITLE = "Java-programmering"
PLAYLIST_ID = "PLIrUJXSXz9cmvNZ_Y0QT-r25efmN42rm5"
ENTRY_RE = re.compile(r"^\s*\*\s+\[(?P<title>[^\]]+)\]\((?P<url>[^)\s]+)\)(?P<rest>.*)$")

def find_entries(text):
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        m = ENTRY_RE.match(line)
        if m and m.group("title").strip() == TITLE:
            out.append((n, line, m))
    return out

def check(text):
    results = []
    entries = find_entries(text)
    if len(entries) == 0:
        return [("FAIL", f"entry '{TITLE}' not found")]
    if len(entries) > 1:
        results.append(("FAIL", f"entry '{TITLE}' appears {len(entries)} times"))
    n, line, m = entries[0]
    url = urlparse(m.group("url"))
    if url.scheme != "https":
        results.append(("FAIL", f"line {n}: URL must use https"))
    if url.netloc not in ("www.youtube.com", "youtube.com"):
        results.append(("FAIL", f"line {n}: host is not youtube.com"))
    if url.path != "/playlist":
        results.append(("FAIL", f"line {n}: path should be /playlist"))
    ids = parse_qs(url.query).get("list", [])
    if ids != [PLAYLIST_ID]:
        results.append(("FAIL", f"line {n}: playlist id {ids} != [{PLAYLIST_ID}]"))
    if line != line.rstrip():
        results.append(("FAIL", f"line {n}: trailing whitespace"))
    if not results:
        results.append(("PASS", f"line {n}: entry OK"))
    return results

def run_file(path):
    text = Path(path).read_text(encoding="utf-8")
    res = check(text)
    for lvl, msg in res:
        print(f"[{lvl}] {msg}")
    return 0 if all(l != "FAIL" for l, _ in res) else 1

def self_test():
    fx = Path(__file__).resolve().parents[2] / "work/R10-T030/fixtures"
    cases = {"good.md": True, "missing.md": False, "bad_id.md": False,
             "duplicate.md": False, "http_url.md": False}
    failed = 0
    for name, should_pass in cases.items():
        p = fx / name
        if not p.exists():
            print(f"[ERROR] missing fixture {p}"); failed += 1; continue
        ok = all(l != "FAIL" for l, _ in check(p.read_text(encoding="utf-8")))
        status = "ok" if ok == should_pass else "MISMATCH"
        if status != "ok": failed += 1
        print(f"{name}: expected {'pass' if should_pass else 'fail'} -> {status}")
    print("SELF-TEST", "PASSED" if failed == 0 else "FAILED")
    return 0 if failed == 0 else 1

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true", help="run against offline fixtures")
    ap.add_argument("--file", default=str(TARGET_FILE), help="markdown file to check")
    a = ap.parse_args()
    sys.exit(self_test() if a.self_test else run_file(a.file))

if __name__ == "__main__":
    main()
