# R10-T043: Duplicate Detection (`more/problem-sets-competitive-programming.md`)

Scoped duplicate URL detector for `more/problem-sets-competitive-programming.md`.

## Selected Entries

- Line 13 (`Competitive Programming`): **A Way to Practice Competitive Programming** — `https://github.com/E869120/Competitive-Programming/blob/master/%5BTutorial%5D%20A%20Way%20to%20Practice%20Competitive%20Programming.pdf`
- Line 14 (`Competitive Programming`): **A2 Online Judge** — `https://a2oj.netlify.app`
- Line 15 (`Competitive Programming`): **Algorithms for Competitive Programming** — `https://cp-algorithms.com`

## Behavior

- Groups exact duplicate URLs and conservative URL-normalization matches (lowercase scheme/host, strip default ports `:80`/`:443`, strip trailing `/` on root path only).
- Keeps query parameters (`?track=dp` vs `?track=graphs`) and meaningful fragments (`#part-1` vs `#part-2`, `#/table` vs `#/stats`) distinct so they are never auto-merged.
- Detects that `https://a2oj.netlify.app` appears on both Line 14 (`### Competitive Programming`) and Line 100 (`### Ladders`) and records it as a manually reviewed candidate pair (`auto_delete=false`).
- Never deletes or mutates links automatically.

## Usage

```bash
# Offline self-test (required check; exits non-zero if any assertion fails)
python3 tools/course_checks/r10-t043.py --self-test

# Scoped duplicate report on more/problem-sets-competitive-programming.md
python3 tools/course_checks/r10-t043.py --json
```
