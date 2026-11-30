# R10-T040 Evidence — Maintenance Workflow (`courses/free-courses-ko.md`)

- **Student**: Guni Sonthalia (`2601010140`)
- **Task**: `R10-T040` (Issue #20)
- **Observation Date**: `2026-11-30`
- **Tool Versions**: Python `3.14.6` (stdlib only), Git `2.54.0`

## Inputs

- Target catalogue file: `courses/free-courses-ko.md`
  - Line 45 (`Algorithms & Data Structures`): `실전 알고리즘 강좌` — `https://www.youtube.com/playlist?list=PLRx0vPvlEmdDHxCvAQS1_6XV4deOwfVrz` (`- 동빈나`)
  - Line 46 (`Algorithms & Data Structures`): `알고리즘 강좌` — `https://www.youtube.com/playlist?list=PLNvbgg5to7cfAx80VeQFW1Sq1mHGfiECo` (`- 권오흠`)
  - Line 47 (`Algorithms & Data Structures`): `이상진의 자료구조 (2017)` — `https://www.youtube.com/playlist?list=PL7mmuO705dG12pP82RPUR3wdD5dbYu9gZ` (`- 프리렉`)
- Offline fixtures:
  - `tools/course_checks/fixtures/r10-t040/valid.md`
  - `tools/course_checks/fixtures/r10-t040/needs_attention.md`
  - `tools/course_checks/fixtures/r10-t040/observations.json`
- Saved outputs:
  - `work/R10-T040/self_test_actual.json`
  - `work/R10-T040/scoped_report.json`

## Expected vs. Actual Results (Offline Self-Test)

Command: `python3 tools/course_checks/r10-t040.py --self-test` (exit code `0`)

| Case | Expected | Actual | Result |
|---|---|---|---|
| `valid.md` deterministic stability | Identical JSON output across consecutive runs; 3 entries `no_change_needed` | Identical JSON output (`stable=True`); 3 entries `no_change_needed` | PASS |
| `needs_attention.md` L8 (`youtu.be`) | `shortened_youtube_url=True`, `after_metadata` expanded | Expanded URL in `after_metadata` | PASS |
| `needs_attention.md` L9 (`(YouTube)` label) | `lists_youtube_as_platform=True`, `after_metadata` strips `(YouTube)` | Stripped `(YouTube)` in `after_metadata` | PASS |
| `needs_attention.md` L10 (`HTTP 503`) | `allow_auto_remove=False`, retain and retry later | `allow_auto_remove=False` | PASS |
| `courses/free-courses-ko.md` scoped lines | Exact source lines `[45, 46, 47]`, `no_change_needed` | `[45, 46, 47]`, `no_change_needed` | PASS |
| Negative assertion check | Raises `AssertionFailure` (exit `1`) | Verified `True` | PASS |

## Live Verification Summary (`2026-11-30`)

All 3 Korean playlist URLs returned HTTP `200`, use full `https://www.youtube.com/playlist?list=...` URLs, credit their creators (`동빈나`, `권오흠`, `프리렉`) without generic `YouTube` platform tags, and appear in alphabetical order on lines 45–47. No catalogue edit to `courses/free-courses-ko.md` is needed.
