# R10-T023 check evidence

## Input

`books/free-programming-books-cs.md` fetched from `s-and-ai-ru-6/free-programming-books` branch `main` (blob `ab53a535272c181c8b9a3bb5c11d220eb546ea90`). The checker intentionally considers only the three assigned entries:

- line 32 — Bash očima Bohdana Milara
- line 37 — Systémové programování v jazyce C#
- line 42 — Moderní programování objektových aplikací v C++

## Expected versus actual

| Check | Expected | Actual |
|---|---|---|
| Scan selected entries | 3 entries; preserve line numbers | 3 entries; source lines are 32, 37, 42 |
| Duplicate candidates in current catalogue | none expected unless two URLs match | none exact; none conservative normalization |
| Catalogue edits | no deletion without reviewed evidence | no catalogue entry removed |
| Self-test: exact URLs | detected | PASS |
| Self-test: host case/default port/trailing slash | normalized candidate | PASS |
| Self-test: distinct fragments | remain distinct | PASS |
| Self-test: distinct query parameters | remain distinct | PASS |
| Self-test: source line numbers | retained | PASS |

## Commands and versions

```text
python3 tools/course_checks/r10-t023.py
Scanned 3 assigned entries in books/free-programming-books-cs.md
Exact duplicate URL: none
Conservative normalization match; review manually: none
No duplicate candidates. No catalogue entries were removed.

python3 tools/course_checks/r10-t023.py --self-test
PASS same URL is found exactly
PASS host case/default port/trailing slash normalize
PASS different fragments remain distinct
PASS query-dependent resources remain distinct
PASS line numbers are retained

Python 3.14.7
```

All fixtures are offline. No live requests were made. The GitHub-hosted catalogue snapshot was read from the organization repository `main` branch; it was not modified.
