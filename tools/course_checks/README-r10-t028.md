# R10-T028: playground list checker

Offline checker for the section of `more/free-programming-playgrounds-ru.md`
that contains `Python онлайн: запусти код в браузере`.

    python3 tools/course_checks/r10-t028.py --self-test
    python3 tools/course_checks/r10-t028.py --file more/free-programming-playgrounds-ru.md
    python3 tools/course_checks/r10-t028.py --file more/free-programming-playgrounds-ru.md --live

Checks (all report source line numbers): bullet syntax, heading hierarchy,
alphabetical order within the section, trailing whitespace, entry present
exactly once with Cyrillic title and URL preserved.

Read-only. It never edits the catalogue and never removes a link. `--live`
makes one advisory request (10 s timeout); a failed request is only a WARN.
Exit code 0 = pass, 1 = any FAIL / failed self-test assertion.
