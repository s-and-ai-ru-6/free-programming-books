# R10-T027 evidence

## Input

`casts/free-podcasts-screencasts-fa_IR.md` from the organization fork's `main`
branch (blob `facb6920570814b714af8a7ee41780ad5253770a`). The checker scans only
the three assigned entries at lines 11, 12, and 17. It did not make live HTTP
requests during verification.

## Expected versus actual

| Fixture | Expected classification | Actual | Removal recommendation |
|---|---|---|---|
| 200 | success | success | no |
| 404 | missing resource | missing resource | no, manual confirmation required |
| 429 | rate limited | rate limited | no |
| 403 | forbidden | forbidden | no |
| HEAD 405, then GET 200 | fallback to GET and succeed | methods `[HEAD, GET]`; success | no |
| timeout | timeout | timeout | no |
| DNS error | DNS failure | DNS failure | no |
| 404 with explicit manual confirmation | missing resource | missing resource | yes, only after confirmation |

The current source list validates with no problems. No links were removed or
proposed for removal. The network probe is optional and limited to the three
selected URLs, one at a time, with a five-second timeout by default.

## Commands and versions

```text
python3 tools/course_checks/r10-t027.py --self-test
PASS selected source rows and categories are valid
PASS HTTP 200 is success
PASS HTTP 404 is missing but never auto-recommends removal
PASS HTTP 429 is rate limited
PASS HTTP 403 is forbidden
PASS HEAD 405 falls back to GET 200
PASS timeout is distinguished
PASS DNS failure is distinguished
PASS only manually confirmed missing resources can be recommended

python3 tools/course_checks/r10-t027.py
scanned: 3; problems: []

Python 3.14.7
```
