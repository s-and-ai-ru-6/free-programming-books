# R10-T042: Redirect Verification (`courses/free-courses-fi.md`)

Scoped redirect-chain verification checker for `courses/free-courses-fi.md`.

## Selected Entries

- Line 11 (`C#`): **Jyväskylän yliopiston C#-kieli ohjelmointikurssi** — `https://tim.jyu.fi/view/kurssit/tie/ohj1/moniste/Ohjelmointi-1`
- Line 16 (`Other`): **Elements of AI** — `https://www.elementsofai.com/fi/`
- Line 17 (`Other`): **Koodiaapinen** — `https://koodiaapinen.fi`

## Behavior

- Preserves exact 1-based source line numbers and section headings.
- Resolves redirect chains using a bounded request budget (`max_hops + 1`, default `max_hops=5`).
- Distinguishes `ok_direct` (`200`), `moved_permanently` (`301`/`308 -> 200`), `temporary_redirect` (`302`/`303`/`307 -> 200`), `redirect_loop`, `login_wall`, and `transient_failure` (`timeout`, `429`, `5xx`).
- Never recommends automatic link deletion on a single automated check failure (`allow_auto_remove=false`).

## Usage

```bash
# Offline self-test (required check; exits non-zero if any assertion fails)
python3 tools/course_checks/r10-t042.py --self-test

# Offline scoped inventory of the 3 assigned entries
python3 tools/course_checks/r10-t042.py

# Live serial check of only the 3 fixed entries (bounded timeout and hop budget)
python3 tools/course_checks/r10-t042.py --live --timeout 10 --max-hops 5 --json
```
