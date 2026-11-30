# R10-T043 Evidence — Duplicate Detection (`more/problem-sets-competitive-programming.md`)

- **Student**: Guni Sonthalia (`2601010140`)
- **Task**: `R10-T043` (Issue #17)
- **Observation Date**: `2026-11-30`
- **Tool Versions**: Python `3.14.6` (stdlib only), Git `2.54.0`

## Inputs

- Target catalogue file: `more/problem-sets-competitive-programming.md`
  - Line 13 (`Competitive Programming`): `A Way to Practice Competitive Programming` — `https://github.com/E869120/Competitive-Programming/blob/master/%5BTutorial%5D%20A%20Way%20to%20Practice%20Competitive%20Programming.pdf`
  - Line 14 (`Competitive Programming`): `A2 Online Judge` — `https://a2oj.netlify.app`
  - Line 15 (`Competitive Programming`): `Algorithms for Competitive Programming` — `https://cp-algorithms.com`
- Offline fixtures:
  - `tools/course_checks/fixtures/r10-t043/entries.md`
  - `tools/course_checks/fixtures/r10-t043/expected.json`
- Saved outputs:
  - `work/R10-T043/self_test_actual.json`
  - `work/R10-T043/scoped_report.json`

## Expected vs. Actual Results (Offline Self-Test)

Command: `python3 tools/course_checks/r10-t043.py --self-test` (exit code `0`)

| Assertion | Expected | Actual | Result |
|---|---|---|---|
| Exact duplicate URLs in fixture | `["https://example.org/judge"]` | `["https://example.org/judge"]` | PASS |
| Conservative normalized URLs in fixture | `["https://example.org", "https://example.org/Path/Item"]` | `["https://example.org", "https://example.org/Path/Item"]` | PASS |
| Query/fragment URLs kept distinct | 6 URLs unmerged (`?track=dp` vs `?track=graphs`, `#part-1` vs `#part-2`, `#/table` vs `#/stats`) | 6 URLs unmerged | PASS |
| Target file duplicate pair detected | `[14, 100]` (`https://a2oj.netlify.app`) | `[14, 100]` | PASS |
| Negative assertion check | Raises `AssertionFailure` (exit `1`) | Verified `True` | PASS |

## Manual Verification of Scoped Entries (2026-11-30)

1. **Line 13 (`A Way to Practice Competitive Programming`)**: Unique in file. Automated `urllib` returned HTTP `503`, but `gh api repos/E869120/Competitive-Programming/contents/[Tutorial]%20A%20Way%20to%20Practice%20Competitive%20Programming.pdf` confirmed the 439,848-byte PDF exists at that exact URL (not a dead link; never remove on a single automated failure).
2. **Line 14 & Line 100 (`A2 Online Judge`, `https://a2oj.netlify.app`)**: Exact duplicate pair `(L14, L100)`. Live check returned HTTP `200` with page title `Static A2OJ` ("This website contains static pages/ladders of A2OJ"). Recorded as a manually reviewed proposed deletion (`keep_line: 100` under `### Ladders`, `proposed_delete_line: 14` under `### Competitive Programming`, `auto_delete: false`) without modifying existing catalogue entries automatically.
3. **Line 15 (`Algorithms for Competitive Programming`, `https://cp-algorithms.com`)**: Unique in file; live check returned HTTP `200`.
