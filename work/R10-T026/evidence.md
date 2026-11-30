# R10-T026 evidence

## Input

`casts/free-podcasts-screencasts-my.md` from the organization fork's `main`
branch (blob `a71ed7233d5ea1ba44b382b5b6db4c9b8cdadffc`). The checker scans the
assigned React entry at line 8. The test fixtures are plain local Markdown and
do not perform HTTP requests.

## Expected versus actual

| Check | Expected | Actual |
|---|---|---|
| Current list entry | One row, expected title, URL, category, and line | One row; exact URL and React category at line 8 |
| Valid fixture | Pass | Pass |
| Malformed row without a URL | Fail | Reported `missing-url` at line 3 |
| Unusual URL characters | Preserve `%`, `+`, `&`, `=`, and `#` exactly | Preserved the entire fixture URL without normalization |
| Network access | Not needed | No requests made |

## Commands and versions

```text
python3 tools/course_checks/r10-t026.py --self-test
PASS valid row in the expected category passes
PASS malformed row without a URL fails
PASS unusual URL characters are preserved exactly

python3 tools/course_checks/r10-t026.py
scanned: 1; problems: []

Python 3.14.7
```

No catalogue edits were necessary; the source row already matches the assigned
category and URL.
