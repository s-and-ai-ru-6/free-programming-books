# R10-T042 Evidence — Redirect Verification (`courses/free-courses-fi.md`)

- **Student**: Guni Sonthalia (`2601010140`)
- **Task**: `R10-T042` (Issue #16)
- **Observation Date**: `2026-11-30`
- **Tool Versions**: Python `3.14.6` (stdlib only), Git `2.54.0`

## Inputs

- Target catalogue file: `courses/free-courses-fi.md`
  - Line 11 (`C#`): `Jyväskylän yliopiston C#-kieli ohjelmointikurssi` — `https://tim.jyu.fi/view/kurssit/tie/ohj1/moniste/Ohjelmointi-1`
  - Line 16 (`Other`): `Elements of AI` — `https://www.elementsofai.com/fi/`
  - Line 17 (`Other`): `Koodiaapinen` — `https://koodiaapinen.fi`
- Offline fixtures:
  - `tools/course_checks/fixtures/r10-t042/entries.md`
  - `tools/course_checks/fixtures/r10-t042/cases.json`
- Saved outputs:
  - `work/R10-T042/self_test_actual.json`
  - `work/R10-T042/scoped_inventory.json`
  - `work/R10-T042/live_verification.json`

## Expected vs. Actual Results (Offline Self-Test)

Command: `python3 tools/course_checks/r10-t042.py --self-test` (exit code `0`)

| Line | Case | Expected Classification | Actual Classification | Expected Final URL | Actual Final URL | Result |
|---:|---|---|---|---|---|---|
| 9 | Fixture Direct 200 | `ok_direct` | `ok_direct` | `https://fixture.example/ok` | `https://fixture.example/ok` | PASS |
| 10 | Fixture Moved 301 | `moved_permanently` | `moved_permanently` | `https://fixture.example/new-official/` | `https://fixture.example/new-official/` | PASS |
| 15 | Fixture Temporary 302 | `temporary_redirect` | `temporary_redirect` | `https://fixture.example/maintenance-mirror` | `https://fixture.example/maintenance-mirror` | PASS |
| 16 | Fixture Redirect Loop | `redirect_loop` | `redirect_loop` | `null` | `null` | PASS |
| 17 | Fixture Timeout | `transient_failure` | `transient_failure` | `null` | `null` | PASS |
| 18 | Fixture Login Wall | `login_wall` | `login_wall` | `https://fixture.example/login` | `https://fixture.example/login` | PASS |
| 19 | Fixture Rate Limit 429 | `transient_failure` | `transient_failure` | `null` | `null` | PASS |

- Negative assertion verification: verified failing assertion triggers `AssertionFailure` and exits non-zero (`1`).
- Automatic removal flag (`allow_auto_remove`): `false` for all cases.

## Live Verification (Serial, Bounded Timeout 10s, Max Hops 5)

Command: `python3 tools/course_checks/r10-t042.py --live --timeout 10 --max-hops 5 --json`

- Line 11 (`https://tim.jyu.fi/view/kurssit/tie/ohj1/moniste/Ohjelmointi-1`): HTTP `200`, 0 hops, `ok_direct`, action `keep_unchanged`.
- Line 16 (`https://www.elementsofai.com/fi/`): HTTP `200`, 0 hops, `ok_direct`, action `keep_unchanged`.
- Line 17 (`https://koodiaapinen.fi`): HTTP `200`, 0 hops, `ok_direct`, action `keep_unchanged`.

## Conclusion

All 3 assigned entries resolve directly with HTTP `200` and no redirects as of `2026-11-30`. No catalogue edit to `courses/free-courses-fi.md` is needed.
