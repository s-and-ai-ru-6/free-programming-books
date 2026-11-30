# R10-T026 offline screencast check

Run from the repository root with Python 3:

```sh
python3 tools/course_checks/r10-t026.py
python3 tools/course_checks/r10-t026.py --self-test
```

The default scan is limited to **Learn React Docker And Containerized In
Myanmar Language** in `casts/free-podcasts-screencasts-my.md`. It validates the
entry's Markdown link and its placement under the `React` category, retaining
the source line number in the JSON report. A missing entry or URL, duplicate,
wrong URL, or wrong category returns a failing status.

The self-test uses only local fixtures. It checks a valid row, a malformed row
without a URL, and exact preservation of URL characters such as `%`, `+`, `&`,
`=`, and `#`. The checker has no live availability checks and no network
dependency.
