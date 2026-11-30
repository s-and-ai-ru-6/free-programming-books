# R10-T039: Access Requirements (`casts/free-podcasts-screencasts-de.md`)

Scoped access-requirement checker for `casts/free-podcasts-screencasts-de.md`.

## Selected Entry

- Line 8 (`Python`): **Python Podcast** — `https://python-podcast.de/show` (`- Jochen, Dominik (podcast)`)

## Behavior

- Preserves exact 1-based line numbers and section names.
- Classifies access requirements (`free_open`, `registration_required`, `registration_requested`, `payment_required`, `environment_required`, and `unverified`).
- Labels unavailable/timed-out resources as `unverified` rather than `free` or `broken`.
- Cites the official resource URL on every claim, strips/never stores credentials, and never auto-removes links on automated check failures.

## Usage

```bash
# Offline self-test (required check; exits non-zero if any assertion fails)
python3 tools/course_checks/r10-t039.py --self-test

# Offline scoped report
python3 tools/course_checks/r10-t039.py --json

# Live bounded probe of https://python-podcast.de/show
python3 tools/course_checks/r10-t039.py --live --timeout 10 --json
```
