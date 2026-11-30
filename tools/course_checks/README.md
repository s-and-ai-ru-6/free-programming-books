# course_checks: R10-T030

Offline checker for the `Java-programmering` entry in `courses/free-courses-no.md`.

## Usage
    python3 tools/course_checks/r10-t030.py --self-test
    python3 tools/course_checks/r10-t030.py --file courses/free-courses-no.md

## What it checks
- Entry exists exactly once
- URL is https, youtube.com, /playlist
- Playlist ID is PLIrUJXSXz9cmvNZ_Y0QT-r25efmN42rm5
- No trailing whitespace

## Notes
Stdlib only, no network. Fixtures: work/R10-T030/fixtures/. Evidence: work/R10-T030/.
Exit code 0 = pass, 1 = fail.
