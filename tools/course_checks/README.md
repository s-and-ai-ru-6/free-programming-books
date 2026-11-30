# Telugu course category check (R10-T034)

Run the check from the repository root with Python 3.

```sh
python3 tools/course_checks/r10-t034.py
python3 tools/course_checks/r10-t034.py --self-test
```

The check reads `courses/free-courses-te.md` and tracks level-three categories.
It identifies the three assigned entries by URL, compares their placement with
the expected category, and prints the catalogue line number for each match.
It also reports missing or repeated selected entries and repeated Android or
Angular headings. Exit status `1` indicates a check or fixture assertion
failed. Exit status `2` indicates a usage or input error. Both commands run offline.

| Expected category | Selected entry |
| --- | --- |
| Android | [Android Development course in 2 Hours in Telugu](https://www.youtube.com/watch?v=7ZLKpN8vXLo) |
| Android | [Android App Development Tutorials For Beginners in Telugu Android Studio](https://www.youtube.com/playlist?list=PLeCpoxUq3EhmgHp7KI-Ih3X2PcNYRtC5y) |
| Angular | [Angular In Telugu \| ANGULAR 10 IN TELUGU \| angular in telugu \| ANGULAR INTRODUCTION FOR BEGINNERS(2021)](https://www.youtube.com/watch?v=9MxS8oNlnMM) |

The fixtures cover valid placement, an Android playlist moved under Angular,
and a repeated Android heading. The valid fixture also includes an unrelated
URL whose title mentions Android to demonstrate that the check uses the URL.
