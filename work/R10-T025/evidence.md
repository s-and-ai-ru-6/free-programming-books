# R10-T025 evidence

## Input and official source comparison

Input: `courses/free-courses-mr.md` from `main`, checked at lines 19, 24, and
25. The official YouTube playlist pages returned the following titles. The
playlist IDs in the catalogue match the selected official pages; no catalogue
change is proposed. The page content available during this check did not expose
the uploader name, so the existing provider attributions are retained without
claiming independent confirmation.

| Entry | Official source | Observed playlist title | Catalogue title / attribution | Proposed value |
|---|---|---|---|---|
| Android App Development in Marathi | https://www.youtube.com/playlist?list=PLy1NOWTMDFjDLCgmxRNLDJtlutJOYl2d7 | अँड्रॉइड ऍप डेव्हलपमेंट मराठी \| Android App Development in Marathi | Same title; provider `उत्तर` | No change; preserve escaped pipe and attribution |
| Angular in Marathi | https://www.youtube.com/playlist?list=PLpDAynbYcV3sruD9MNfmZtimPCKHicA2V | Angular in Marathi | Same title; provider `Finishing School` | No change |
| Angular Tutorials in Marathi | https://www.youtube.com/playlist?list=PLMs908ICeVMEBw4CevNdPvvIJDaQV1ISN | Angular Tutorials in Marathi | Same title; provider `Developers Marathi` | No change |

The exact stored playlist URLs also match the selected playlist IDs. Since the
observed title and URL evidence does not prove a correction is needed, the
catalogue remains unchanged.

## Expected versus actual

| Check | Expected | Actual |
|---|---|---|
| Current selected entries | 3 with title, URL, provider, category, and line | 3; lines 19, 24, 25; no missing fields |
| Missing provider fixture | Fail | Failed as expected at the assigned Android entry |
| Missing URL fixture | Fail | Failed as expected at the assigned Android entry |
| Official title/playlist match | Preserve supported metadata; report any mismatch | All three observed titles and playlist IDs match; no proposed edit |

## Commands and versions

```text
python3 tools/course_checks/r10-t025.py --self-test
PASS all expected title, URL, attribution, and category fields are present
PASS a missing provider attribution fails
PASS a missing playlist URL fails

python3 tools/course_checks/r10-t025.py
scanned: 3; problems: []

Python 3.14.7
```

The checker and fixtures use only the Python standard library and local files.
