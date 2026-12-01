# R10-T029 expected vs actual
| Fixture | Expected | Actual |
|---|---|---|
| good.md, with_note.md | pass | see self-test-actual.txt |
| missing.md | fail (file-level) | see self-test-actual.txt |
| malformed.md | fail line 5 | see self-test-actual.txt |
| unsorted.md | fail line 7 | see self-test-actual.txt |
| cred_url.md | fail line 5 | see self-test-actual.txt |
| obs_open / login_redirect / register / payment | no-barrier-signals / login-required / registration-signals / payment-signals | see self-test-actual.txt |
| obs_timeout / obs_403 | unverified (never free/broken) | see self-test-actual.txt |
