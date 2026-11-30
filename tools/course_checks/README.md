# R10-T030 — Course Verification Checker

> **Student:** Vaibhav Jindal (2601010374)  
> **Task:** R10-T030 (5 of 5)  
> **Repository:** [s-and-ai-ru-6/free-programming-books](https://github.com/s-and-ai-ru-6/free-programming-books)  
> **Branch:** `student/2601010374`

## Purpose

This tool performs a **scoped verification report** for a single learning resource listed in the [EbookFoundation/free-programming-books](https://github.com/EbookFoundation/free-programming-books) catalogue.

### Selected Course

| Field       | Value |
|-------------|-------|
| **Title**   | Java-programmering |
| **Source**   | `courses/free-courses-no.md` (line 8) |
| **URL**     | https://www.youtube.com/playlist?list=PLIrUJXSXz9cmvNZ_Y0QT-r25efmN42rm5 |
| **Attribution** | UDL.no |

## Quick Start

```bash
# From the repository root:

# Run the full verification report (with URL check)
python3 tools/course_checks/r10-t030.py

# Run in offline mode (skip URL verification)
python3 tools/course_checks/r10-t030.py --offline

# Run the self-test suite (no network required)
python3 tools/course_checks/r10-t030.py --self-test

# Save report to a file
python3 tools/course_checks/r10-t030.py --output work/R10-T030/actual/report.json

# Check a specific file
python3 tools/course_checks/r10-t030.py --file courses/free-courses-no.md
```

## Requirements

- **Python 3.6+** (uses only the standard library — no `pip install` needed)
- No external dependencies

## What It Does

1. **Reads** the target markdown file (`courses/free-courses-no.md`)
2. **Parses** all list-item entries with their line numbers, titles, URLs and attributions
3. **Locates** the "Java-programmering" entry
4. **Validates** formatting against `CONTRIBUTING.md` guidelines:
   - `* [Title](URL) - Attribution` format
   - HTTPS preference
   - No URL shorteners
   - Proper spacing
5. **Checks the URL** (unless `--offline`):
   - HTTP 200 → ✅ reachable
   - HTTP 404 → ❌ unreachable (but warns against removal on single failure)
   - HTTP 429 / 5xx / timeout → ⚠️ inconclusive (treats as temporary)
   - Redirect → noted with final URL
6. **Produces** a deterministic JSON report with:
   - Before/after metadata
   - Observed **facts** (what happened)
   - Advisory **recommendations** (what to do about it)
   - Overall status: `PASS`, `PASS_WITH_WARNINGS`, `INCONCLUSIVE`, `NEEDS_REVIEW`, or `ERROR_*`

## Design Principles

| Principle | Implementation |
|-----------|---------------|
| **No destructive changes** | The script only reads and reports — it never modifies the catalogue |
| **Single failure ≠ removal** | HTTP 404 triggers "NEEDS_REVIEW", not automatic removal |
| **Temporary errors are inconclusive** | HTTP 429, 500, 502, 503, 504 and timeouts are treated as temporary |
| **Redirects ≠ dead links** | Redirects are detected and reported separately from failures |
| **Facts vs. recommendations** | The report clearly separates what was observed from what is advised |
| **Deterministic output** | JSON keys are sorted, timestamps are UTC, same input → same structure |
| **Offline support** | `--offline` flag and fixture-based self-tests work without network |

## Self-Test Suite

The `--self-test` flag runs 12 offline unit tests using fixture data:

| # | Test | What it verifies |
|---|------|-----------------|
| 1 | `test_valid_entry` | Valid fixture is parsed correctly |
| 2 | `test_missing_entry` | Missing entry returns None |
| 3 | `test_malformed_entry` | Malformed markdown doesn't crash the parser |
| 4 | `test_format_valid` | Correct entry passes format validation |
| 5 | `test_url_check_success` | Mocked HTTP 200 → "reachable" |
| 6 | `test_url_check_timeout` | Mocked timeout → "inconclusive" |
| 7 | `test_url_check_rate_limit` | Mocked HTTP 429 → "inconclusive" (not "unreachable") |
| 8 | `test_url_check_redirect` | Mocked redirect → detected, still "reachable" |
| 9 | `test_url_check_not_found` | Mocked HTTP 404 → "unreachable" with removal warning |
| 10 | `test_full_report_offline` | Full report builds from valid fixture |
| 11 | `test_report_missing_file` | Handles non-existent file gracefully |
| 12 | `test_report_missing_entry` | Handles file without target entry |

## Fixtures

Located in `tools/course_checks/fixtures/`:

| File | Purpose |
|------|---------|
| `valid_entry.md` | A correct `free-courses-no.md` with Java-programmering |
| `missing_entry.md` | A file that lacks the target entry |
| `malformed_entry.md` | Entries with formatting errors |
| `mock_success.json` | Expected result for HTTP 200 |
| `mock_timeout.json` | Expected result for timeout |
| `mock_rate_limit.json` | Expected result for HTTP 429 |
| `mock_redirect.json` | Expected result for redirect |
| `mock_confirmed_failure.json` | Expected result for HTTP 404 |

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | PASS, PASS_WITH_WARNINGS, or INCONCLUSIVE |
| `1` | NEEDS_REVIEW, ERROR_*, or self-test failure |

## Evidence Directory

Test evidence is stored in `work/R10-T030/`:

```
work/R10-T030/
├── inputs/          # Copies of fixture inputs used
├── expected/        # Expected JSON reports
├── actual/          # Actually generated reports
├── tool-versions.txt
└── test-results.txt
```

## License

This tool is part of an academic assignment. The underlying repository is licensed under [CC BY 4.0](../LICENSE).
