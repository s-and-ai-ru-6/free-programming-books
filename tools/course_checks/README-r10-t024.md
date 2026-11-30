# R10-T024 category placement checker

Run from the repository root with Python 3:

```sh
python3 tools/course_checks/r10-t024.py
python3 tools/course_checks/r10-t024.py --self-test
```

The checker reads only the three assigned entries in
`casts/free-podcasts-screencasts-fr.md` and checks their explicit categories:

| Entry | Required category |
|---|---|
| Le podcast AWS en français | Cloud computing |
| Les Cast Codeurs Podcast | Java |
| Artisan Developpeur | Langage Agnostique |

It reports misplaced or repeated entries and repeated category headings, with
source line numbers. Category decisions are based on this assignment mapping,
not keyword guesses. The checker only reports; it does not move or remove links.
The self-test uses local fixtures for valid placement, a deliberate
misclassification, and a repeated heading. It has no network dependency.
