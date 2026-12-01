# R10-T032: Redirect Verification

## Purpose
Checks redirect-chain handling for three selected entries in `courses/free-courses-bn.md`.

## Selected entries
- Android Bangla Tutorials
- Android Firebase Bangla Tutorials
- Android SQLite Database Bangla Tutorials

## Run the checker
python3 tools/course_checks/r10-t032.py

## Run offline tests
python3 tools/course_checks/r10-t032.py --self-test

## Classifications
- HTTP 200: success
- HTTP 301, 302, 303, 307, 308: follow redirect
- Repeated URL: redirect loop
- Timeout: timeout
- HTTP 401 or 403: login or access wall
- HTTP 429 or 5xx: transient failure
- Request limit reached: budget exceeded

## Safety
Offline tests use simulated responses and make no live requests. The optional --live mode checks only the three assigned URLs. Neither mode modifies catalogue entries.

A timeout, rate limit, or access restriction is not proof that a resource is permanently unavailable. Manually verify redirects before proposing catalogue corrections. Record the final official URL and observation date.

## Live verification

Optional live check for only the three selected entries:

python3 tools/course_checks/r10-t032.py --live --timeout 5 --max-requests 5

The checker follows redirects one request at a time, with a five-second
timeout and a maximum of five requests per entry by default.

Live results are observations at a particular time, not a guarantee
of future availability. Rate limits and access restrictions must not
be treated as proof that a resource is dead.

## Offline fixture evidence

Fixtures are stored in `work/R10-T032/fixtures/redirect-cases.json`.
Expected-versus-actual results are saved in
`work/R10-T032/evidence/fixture-results.txt`.

Live report, self-test output and Python version are saved in
`work/R10-T032/evidence/`.
