#!/usr/bin/env python3
"""R10-T028: offline checker for the playground list section in
more/free-programming-playgrounds-ru.md that holds the entry
'Python онлайн: запусти код в браузере'.

Checks: bullet syntax, heading hierarchy, alphabetical order, trailing
whitespace, entry present exactly once with title/URL preserved.
Read-only: it never edits the catalogue and never removes a link.
"""
import argparse, re, sys
from pathlib import Path

TARGET_FILE = Path("more/free-programming-playgrounds-ru.md")
TITLE = "Python онлайн: запусти код в браузере"
URL = "https://koddo.ru/playground/python"

HEADING_RE = re.compile(r"^(#{1,6})\s+(\S.*?)\s*$")
BULLET_START_RE = re.compile(r"^\s*[*+-]\s")
ENTRY_RE = re.compile(r"^\* \[(?P<title>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)(?: - (?P<rest>\S.*))?$")


def parse_headings(lines):
    return [(i, len(m.group(1)), m.group(2))
            for i, l in enumerate(lines, 1) if (m := HEADING_RE.match(l))]


def find_section(lines, entry_line):
    """Return (start, end, level, heading_text) of the section holding entry_line."""
    heads = parse_headings(lines)
    above = [h for h in heads if h[0] < entry_line]
    if not above:
        return 1, len(lines), 0, "(no heading)"
    start, level, text = above[-1]
    end = len(lines)
    for ln, lvl, _ in heads:
        if ln > start and lvl <= level:
            end = ln - 1
            break
    return start, end, level, text


def check(text):
    """Return list of (level, line, message). line 0 = whole file."""
    lines = text.splitlines()
    out = []

    # --- locate the target entry by URL ---
    hits = [i for i, l in enumerate(lines, 1) if URL in l]
    if not hits:
        return [("FAIL", 0, f"target URL {URL} not found")]
    if len(hits) > 1:
        out.append(("FAIL", hits[1], f"target URL appears {len(hits)} times (lines {hits})"))
    eline = hits[0]

    m = ENTRY_RE.match(lines[eline - 1])
    if not m:
        out.append(("FAIL", eline, "malformed entry: expected '* [Title](https://url)' optionally followed by ' - note'"))
    else:
        if m.group("title") != TITLE:
            out.append(("FAIL", eline, f"title changed: {m.group('title')!r} != {TITLE!r}"))
        if m.group("url") != URL:
            out.append(("FAIL", eline, f"url changed: {m.group('url')!r}"))

    # --- heading hierarchy (whole file) ---
    prev = None
    for ln, lvl, txt in parse_headings(lines):
        if prev is not None and lvl > prev + 1:
            out.append(("FAIL", ln, f"heading level jumps from H{prev} to H{lvl}: {txt!r}"))
        prev = lvl
    for i, l in enumerate(lines, 1):
        if re.match(r"^#{1,6}[^#\s]", l):
            out.append(("FAIL", i, "heading needs a space after '#'"))

    # --- section scope ---
    start, end, _, head = find_section(lines, eline)
    items = []
    for i in range(start + 1, end + 1):
        l = lines[i - 1]
        if l != l.rstrip():
            out.append(("FAIL", i, "trailing whitespace"))
        if BULLET_START_RE.match(l):
            em = ENTRY_RE.match(l)
            if not em:
                if i != eline:  # target line already reported above
                    out.append(("FAIL", i, "malformed list item"))
            else:
                items.append((i, em.group("title")))

    # --- alphabetical order (case-insensitive) within the section ---
    ordered = sorted(items, key=lambda x: x[1].casefold())
    for pos in range(1, len(items)):
        if items[pos][1].casefold() < items[pos - 1][1].casefold():
            out.append(("FAIL", items[pos][0],
                        f"out of order in section {head!r}: {items[pos][1]!r} should come before {items[pos-1][1]!r}"))
            out.append(("INFO", items[pos][0],
                        "proposed order: " + " | ".join(t for _, t in ordered)))
            break

    if not any(l == "FAIL" for l, _, _ in out):
        out.append(("PASS", eline, f"entry OK in section {head!r} (lines {start}-{end}), {len(items)} items checked"))
    return out


def live_check():
    """Optional, advisory only: one request, 10 s timeout. Never causes removal or failure."""
    import urllib.request
    try:
        req = urllib.request.Request(URL, method="HEAD", headers={"User-Agent": "r10-t028-check"})
        with urllib.request.urlopen(req, timeout=10) as r:
            print(f"[INFO] live: {URL} -> HTTP {r.status}")
    except Exception as e:
        print(f"[WARN] live: {URL} request failed ({e}); NOT a reason to remove the link")


def report(findings):
    for lvl, ln, msg in findings:
        print(f"[{lvl}] line {ln}: {msg}")
    return 1 if any(l == "FAIL" for l, _, _ in findings) else 0


def run_file(path, live):
    text = Path(path).read_text(encoding="utf-8")
    code = report(check(text))
    if live:
        live_check()
    return code


def self_test():
    fx = Path(__file__).resolve().parents[2] / "work/R10-T028/fixtures"
    # name: (should_pass, expected FAIL line or None for file-level)
    cases = {
        "good.md": (True, None),
        "missing.md": (False, 0),
        "malformed.md": (False, 5),
        "heading_skip.md": (False, 3),
        "unsorted.md": (False, 6),
        "trailing_ws.md": (False, 5),
        "duplicate.md": (False, 6),
    }
    failed = 0
    for name, (should_pass, exp_line) in cases.items():
        p = fx / name
        if not p.exists():
            print(f"[ERROR] missing fixture {p}"); failed += 1; continue
        res = check(p.read_text(encoding="utf-8"))
        fails = [ln for l, ln, _ in res if l == "FAIL"]
        ok = (not fails) == should_pass
        if not should_pass and exp_line is not None:
            ok = ok and exp_line in fails
        if name == "good.md":  # non-English text + Markdown link preserved
            ok = ok and any(TITLE in m or "entry OK" in m for _, _, m in res)
            m = ENTRY_RE.match(p.read_text(encoding="utf-8").splitlines()[4])
            ok = ok and bool(m) and m.group("title") == TITLE and m.group("url") == URL
        print(f"{name}: expected {'pass' if should_pass else f'fail@{exp_line}'}, "
              f"actual {'pass' if not fails else f'fail@{fails}'} -> {'ok' if ok else 'MISMATCH'}")
        if not ok:
            failed += 1
    print("SELF-TEST", "PASSED" if failed == 0 else "FAILED")
    return 0 if failed == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--file", default=str(TARGET_FILE))
    ap.add_argument("--live", action="store_true", help="one advisory HTTP request (10 s timeout)")
    a = ap.parse_args()
    sys.exit(self_test() if a.self_test else run_file(a.file, a.live))


if __name__ == "__main__":
    main()
