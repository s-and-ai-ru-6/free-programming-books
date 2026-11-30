# R10-T027 Persian podcast failure classifier

Run from the repository root with Python 3:

```sh
python3 tools/course_checks/r10-t027.py
python3 tools/course_checks/r10-t027.py --self-test
python3 tools/course_checks/r10-t027.py --check-live
```

The checker validates only the three assigned entries in
`casts/free-podcasts-screencasts-fa_IR.md` and retains their source lines. Live
availability checks are optional, serial, and limited to those three URLs. Each
request has a five-second default timeout; `--timeout` accepts only 1–10
seconds.

The classifier distinguishes success, missing resources, forbidden responses,
rate limits, server errors, timeouts, DNS failures, and other network errors.
It retries a `HEAD` response of 405 or 501 with `GET`. A 404/410 is marked for
manual confirmation; the checker never recommends removal until a caller
explicitly marks the result as manually confirmed, and it never edits the
catalogue. Its self-test uses local fixtures and fake responses only.
