# R10-T044 Evidence — Category Consistency (`more/free-programming-playgrounds.md`)

- **Student**: Guni Sonthalia (`2601010140`)
- **Task**: `R10-T044` (Issue #18)
- **Observation Date**: `2026-11-30`
- **Tool Versions**: Python `3.14.6` (stdlib only), Git `2.54.0`

## Inputs

- Target catalogue file: `more/free-programming-playgrounds.md`
  - Line 61 (`Algorithms`): `Data Structures Visualization` — `https://www.cs.usfca.edu/~galles/visualization/Algorithms.html`
  - Line 62 (`Algorithms`): `The Algorithm Visualizer` — `https://algorithm-visualizer.org`
  - Line 63 (`Algorithms`): `visualising data structures and algorithms through animation` — `https://visualgo.net/en`
- Offline fixtures:
  - `tools/course_checks/fixtures/r10-t044/valid.md`
  - `tools/course_checks/fixtures/r10-t044/misplaced.md`
  - `tools/course_checks/fixtures/r10-t044/repeated-heading.md`
  - `tools/course_checks/fixtures/r10-t044/subjects.json`
- Saved outputs:
  - `work/R10-T044/self_test_actual.json`
  - `work/R10-T044/scoped_report.json`

## Expected vs. Actual Results (Offline Self-Test)

Command: `python3 tools/course_checks/r10-t044.py --self-test` (exit code `0`)

| Case | Expected | Actual | Result |
|---|---|---|---|
| `valid.md` (including JS-named algorithm visualizer) | 4 valid placements, 0 misplaced, 0 repeated headings | 4 valid placements, 0 misplaced, 0 repeated headings | PASS |
| `misplaced.md` (SQL sandbox under `### Algorithms`) | 1 misplaced entry at line 12 (`Algorithms` -> `SQL`, citing actual subject) | 1 misplaced entry at line 12 (`Algorithms` -> `SQL`) | PASS |
| `repeated-heading.md` (`### Algorithms` twice) | 1 repeated heading at `[6, 12]` | 1 repeated heading at `[6, 12]` | PASS |
| `more/free-programming-playgrounds.md` scoped check | Lines 61, 62, 63 all `valid_placement` under `Algorithms`, 0 repeated headings | Lines 61, 62, 63 all `valid_placement`, 0 repeated headings | PASS |
| Negative assertion check | Raises `AssertionFailure` (exit `1`) | Verified `True` | PASS |

## Live Verification Notes (2026-11-30)

- `https://algorithm-visualizer.org`: HTTP `200` (`Algorithm Visualizer`).
- `https://www.cs.usfca.edu/~galles/visualization/Algorithms.html`: automated `urllib` check hit `CERTIFICATE_VERIFY_FAILED`; retained unchanged per policy (never remove on a single automated failure).
- `https://visualgo.net/en`: automated `urllib` TLS handshake timed out; retained unchanged per policy.

## Conclusion

All 3 selected entries on lines 61–63 are accurately placed under `### Algorithms` and no headings are repeated. No catalogue edit to `more/free-programming-playgrounds.md` is needed.
