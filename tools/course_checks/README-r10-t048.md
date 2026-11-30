# R10-T048 checker

List: `courses/free-courses-kk.md`

## Selected entries

- line 19: `* [Android](https://bilgen.academy/course/view.php?id=512) (BEGINNER)`
- line 24: `* [HTML/CSS. базалық веб-дизайн құрудағы кодтау.](https://bilgen.academy/course/view.php?id=510) (BEGINNER)`
- line 29: `* [Javascript. Java курсының негізі](https://bilgen.academy/course/view.php?id=506) (BEGINNER)`

## What it does

Checks heading level, blank lines, bullet syntax, Index coverage and alphabetical order of entries and sections, as described in `docs/CONTRIBUTING.md`. Every error carries a source line number. It does not replace `fpb-lint`.

## Run

```bash
python3 tools/course_checks/r10-t048.py --self-test
python3 tools/course_checks/r10-t048.py
```
