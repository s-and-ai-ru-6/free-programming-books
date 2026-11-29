#!/usr/bin/env python3
"""R10‑T024 category placement checker for French podcasts.

This script parses `casts/free-podcasts-screencasts-fr.md` and verifies that
the three entries listed in the issue are placed under the correct heading:

* Le podcast AWS en français           → under **Cloud computing**
* Les Cast Codeurs Podcast            → under **Java**
* Artisan Developpeur                 → under **Langage Agnostique**

It prints a JSON list of problems, each containing the line number and a
human‑readable message.  When invoked with ``--self‑test`` the script loads two
fixture files (see ``work/R10‑T024``) and asserts the expected behaviour.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

MD_PATH = Path(__file__).parents[2] / "casts" / "free-podcasts-screencasts-fr.md"

EXPECTED = {
    "Le podcast AWS en français": "Cloud computing",
    "Les Cast Codeurs Podcast": "Java",
    "Artisan Developpeur": "Langage Agnostique",
}

def parse_md(content: str):
    """Yield (heading, line_no, entry) for each podcast entry.

    The markdown uses level‑3 headings (###) for categories and a bullet line
    ``* [Title](url) (podcast)`` for each entry.
    """
    current_heading = None
    for i, line in enumerate(content.splitlines(), start=1):
        heading_match = re.match(r"^###\s+(.*)", line)
        if heading_match:
            current_heading = heading_match.group(1).strip()
            continue
        entry_match = re.match(r"^\* \[([^\]]+)\]", line)
        if entry_match and current_heading:
            title = entry_match.group(1).strip()
            yield title, current_heading, i

def check(md_text: str):
    problems = []
    for title, heading, line_no in parse_md(md_text):
        if title in EXPECTED:
            expected_heading = EXPECTED[title]
            if heading != expected_heading:
                problems.append({
                    "line": line_no,
                    "title": title,
                    "found": heading,
                    "expected": expected_heading,
                    "msg": f"{title} is under '{heading}' but should be under '{expected_heading}'."
                })
    return problems

def load_fixture(name: str) -> str:
    fixture_path = Path(__file__).parents[2] / "work" / "R10‑T024" / name
    return fixture_path.read_text(encoding="utf-8")

def self_test():
    # success fixture – everything correctly placed
    success_md = load_fixture("success.md")
    probs = check(success_md)
    if probs:
        print("Self‑test FAILED on success fixture:", json.dumps(probs, indent=2))
        sys.exit(1)
    # failure fixture – one entry misplaced
    fail_md = load_fixture("failure.md")
    probs = check(fail_md)
    if not probs:
        print("Self‑test FAILED on failure fixture: no problems detected")
        sys.exit(1)
    # expected exactly one problem for the known misplaced entry
    if len(probs) != 1 or probs[0]["title"] != "Le podcast AWS en français":
        print("Self‑test FAILED: unexpected problem set", json.dumps(probs, indent=2))
        sys.exit(1)
    print("Self‑test passed")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="R10‑T024 category placement checker")
    parser.add_argument("--self-test", action="store_true", help="run built‑in self‑test fixtures")
    args = parser.parse_args()

    if args.self_test:
        self_test()

    if not MD_PATH.is_file():
        print(f"Error: markdown file not found at {MD_PATH}", file=sys.stderr)
        sys.exit(1)
    md_text = MD_PATH.read_text(encoding="utf-8")
    problems = check(md_text)
    print(json.dumps(problems, indent=2))
    sys.exit(0 if not problems else 1)

if __name__ == "__main__":
    main()
