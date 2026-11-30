# R10-T024 evidence

## Input

`casts/free-podcasts-screencasts-fr.md` from the organization fork's `main`
branch (blob `cf3e35ed44e03ec1de21355e5a8878202e50e7e4`). The checker examines
only the three assigned entries; the category mapping is recorded in
`tools/course_checks/README-r10-t024.md`.

## Expected versus actual

| Check | Expected | Actual |
|---|---|---|
| Selected entries | 3, with source lines retained | 3 at lines 10, 15, and 20 |
| Current category placement | Cloud computing / Java / Langage Agnostique | All three match |
| Deliberately misplaced fixture | Report the AWS entry at line 3 | Reported at line 3 |
| Repeated-heading fixture | Report duplicate Cloud computing headings | Reported at lines 1 and 12 |
| Catalogue edits | Only make evidence-backed corrections | No catalogue changes; current categories are correct |

## Commands and versions

```text
python3 tools/course_checks/r10-t024.py --self-test
PASS all selected entries stay in their named categories
PASS a deliberately misplaced entry is reported
PASS a repeated category heading is reported

python3 tools/course_checks/r10-t024.py
scanned: 3; problems: []

Python 3.14.7
```

All fixtures are local Markdown. The checker makes no network requests and
never moves or removes catalogue links.
