# R10-T039 Evidence — Access Requirements (`casts/free-podcasts-screencasts-de.md`)

- **Student**: Guni Sonthalia (`2601010140`)
- **Task**: `R10-T039` (Issue #19)
- **Observation Date**: `2026-11-30`
- **Tool Versions**: Python `3.14.6` (stdlib only), Git `2.54.0`

## Inputs

- Target catalogue file: `casts/free-podcasts-screencasts-de.md`
  - Line 8 (`Python`): `Python Podcast` — `https://python-podcast.de/show` (`- Jochen, Dominik (podcast)`)
- Offline fixtures:
  - `tools/course_checks/fixtures/r10-t039/entries.md`
  - `tools/course_checks/fixtures/r10-t039/cases.json`
- Saved outputs:
  - `work/R10-T039/self_test_actual.json`
  - `work/R10-T039/scoped_report.json`
  - `work/R10-T039/live_verification.json`

## Expected vs. Actual Results (Offline Self-Test)

Command: `python3 tools/course_checks/r10-t039.py --self-test` (exit code `0`)

| Line | Case | Expected Label | Actual Label | Credentials Stored | Result |
|---:|---|---|---|---|---|
| 8 | Python Podcast | `free_open` | `free_open` | `false` | PASS |
| 9 | Fixture Gated Podcast | `registration_required` | `registration_required` | `false` | PASS |
| 10 | Fixture Paid Podcast | `payment_required` | `payment_required` | `false` | PASS |
| 11 | Fixture App Only Podcast | `environment_required` | `environment_required` | `false` | PASS |
| 12 | Fixture Unavailable Podcast | `unverified` | `unverified` | `false` | PASS |

- Negative assertion verification: verified failing assertion raises `AssertionFailure` and exits non-zero (`1`).
- Credential stripping verified (`https://user:secret@example.org/show` -> `https://example.org/show`).

## Live Verification (`2026-11-30`)

Command: `python3 tools/course_checks/r10-t039.py --live --timeout 10 --json`

- Line 8 (`Python Podcast`): `https://python-podcast.de/show` redirected `301` to `https://python-podcast.de/show/` with HTTP `200`.
- Episodes and show notes are publicly readable with no login, account registration, payment, or proprietary app required (`access_label: free_open`, `credentials_stored: false`).

## Conclusion

The selected resource on line 8 is freely and openly accessible; no access restriction note or catalogue modification to `casts/free-podcasts-screencasts-de.md` is needed.
