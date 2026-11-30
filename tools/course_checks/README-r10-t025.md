# R10-T025 Marathi course metadata checker

Run from the repository root with Python 3:

```sh
python3 tools/course_checks/r10-t025.py
python3 tools/course_checks/r10-t025.py --self-test
```

The checker inspects the assigned entries in `courses/free-courses-mr.md` and
validates the catalogue fields it stores: title, playlist URL, provider
attribution, and category heading. It checks the URL and category against the
task's selected entries and reports source line numbers. A missing field,
duplicate entry, or unexpected URL/category fails the check. It does not
request YouTube pages or change catalogue content.

| Entry | Category | Playlist |
|---|---|---|
| अँड्रॉइड ऍप डेव्हलपमेंट मराठी \| Android App Development in Marathi | Android | `PLy1NOWTMDFjDLCgmxRNLDJtlutJOYl2d7` |
| Angular in Marathi | Angular | `PLpDAynbYcV3sruD9MNfmZtimPCKHicA2V` |
| Angular Tutorials in Marathi | Angular | `PLMs908ICeVMEBw4CevNdPvvIJDaQV1ISN` |

The self-test uses only local Markdown fixtures, including missing provider and
missing URL cases, so it runs offline.
