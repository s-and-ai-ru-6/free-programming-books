# R10-T029: access checker for lectii.utm.md entries

Checks the three `lectii.utm.md` entries in `courses/free-courses-ro.md`.

    python3 tools/course_checks/r10-t029.py --self-test
    python3 tools/course_checks/r10-t029.py --file courses/free-courses-ro.md
    python3 tools/course_checks/r10-t029.py --file courses/free-courses-ro.md --live

Catalogue checks (with source line numbers): bullet syntax, entries present once,
title/URL preserved, ordering within section, heading hierarchy, no credential-like text.

Access labels: login-required, registration-signals, payment-signals,
no-barrier-signals, unverified. An unreachable page is `unverified`, never free or broken.
`--live`: 3 sequential requests, 10 s timeout; advisory only, never removes a link.
Stores no credentials, cookies, query strings or page bodies.
Exit code 0 = pass, 1 = any FAIL / failed self-test assertion.
