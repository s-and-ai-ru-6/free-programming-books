# R10-T047 evidence (2026-11-30)

Source commit: `20b8e06ef6acaf2c3c2886faa498984d90cb008e` (the issue pins b4c4cc40; this is the organisation fork's main)
Tools: Python 3.9.6, curl 8.7.1 (x86_64-apple-darwin26.0) libcurl/8.7.1 (SecureTransport) LibreSSL/3.3.6 zlib/1.2.12 nghttp2/1.69.0

## Input

- line 13: `* [C-programmering](https://sv.wikibooks.org/wiki/C-programmering) - Wikibooks`
- line 18: `* [Programmera spel i C++ för nybörjare](https://sv.wikibooks.org/wiki/Programmera_spel_i_C%2B%2B_f%C3%B6r_nyb%C3%B6rjare) - Wikibooks`
- line 23: `* [Pro Git](https://git-scm.com/book/sv/v2) - (HTML) *( :construction: in process)*`

## Findings

No catalogue change: all three selected links returned success.

Seen outside this task's scope and not changed: the Index of this file has no entry for the `Git` section.

## Self-test

Expected: exit 0. Actual: exit 0.

```text
.....
----------------------------------------------------------------------
Ran 5 tests in 0.712s

OK
```

## Self-test with one expectation deliberately broken (`("/429", "rate-limited")` to `("/429", "success")`, temporary copy)

Expected: nonzero exit. Actual: exit 1.

```text
....
======================================================================
FAIL: test_http_labels (__main__.SelfTest) (path='/429')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<tmp>/tools/course_checks/r10-t047.py", line 103, in test_http_labels
    self.assertEqual(classify(self.base + path, timeout=5), expected)
AssertionError: 'rate-limited' != 'success'
- rate-limited
+ success


----------------------------------------------------------------------
Ran 5 tests in 0.711s

FAILED (failures=1)
```

## Run on the list

Expected: exit 0. Actual: exit 0.

```text
selected entries found: 3/3
line 13 | https://sv.wikibooks.org/wiki/C-programmering
line 18 | https://sv.wikibooks.org/wiki/Programmera_spel_i_C%2B%2B_f%C3%B6r_nyb%C3%B6rjare
line 23 | https://git-scm.com/book/sv/v2
```

## Live check

Expected: report only. Actual: exit 0.

```text
selected entries found: 3/3
line 13 | https://sv.wikibooks.org/wiki/C-programmering | success | keep
line 18 | https://sv.wikibooks.org/wiki/Programmera_spel_i_C%2B%2B_f%C3%B6r_nyb%C3%B6rjare | success | keep
line 23 | https://git-scm.com/book/sv/v2 | success | keep
```
