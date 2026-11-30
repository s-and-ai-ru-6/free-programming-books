# R10-T048 evidence (2026-11-30)

Source commit: `20b8e06ef6acaf2c3c2886faa498984d90cb008e` (the issue pins b4c4cc40; this is the organisation fork's main)
Tools: Python 3.9.6, curl 8.7.1 (x86_64-apple-darwin26.0) libcurl/8.7.1 (SecureTransport) LibreSSL/3.3.6 zlib/1.2.12 nghttp2/1.69.0

## Input

- line 19: `* [Android](https://bilgen.academy/course/view.php?id=512) (BEGINNER)`
- line 24: `* [HTML/CSS. базалық веб-дизайн құрудағы кодтау.](https://bilgen.academy/course/view.php?id=510) (BEGINNER)`
- line 29: `* [Javascript. Java курсының негізі](https://bilgen.academy/course/view.php?id=506) (BEGINNER)`

## Findings

No catalogue change: the file has no formatting or ordering problems under these checks.

Seen outside this task's scope and not changed: the three selected bilgen.academy course links redirect a signed-out visitor to a login page (checked in a browser), which asks for the user's IIN and offers account creation.

## Self-test

Expected: exit 0. Actual: exit 0.

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

## Self-test with one expectation deliberately broken (`(9, "malformed row")` to `(8, "malformed row")`, temporary copy)

Expected: nonzero exit. Actual: exit 1.

```text
F.
======================================================================
FAIL: test_malformed_rejected_with_line (__main__.SelfTest)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private<tmp>/tools/course_checks/r10-t048.py", line 72, in test_malformed_rejected_with_line
    self.assertEqual(check(self.read("malformed.md")), [
AssertionError: Lists differ: [(9, 'malformed row'), (11, 'blank line bet[135 chars]ig')] != [(8, 'malformed row'), (11, 'blank line bet[135 chars]ig')]

First differing element 0:
(9, 'malformed row')
(8, 'malformed row')

- [(9, 'malformed row'),
?   ^

+ [(8, 'malformed row'),
?   ^

   (11, 'blank line between entries'),
   (12, 'entry out of alphabetical order'),
   (13, 'need 2 blank lines before heading'),
   (15, 'section missing from Index: Zig')]

----------------------------------------------------------------------
Ran 2 tests in 0.000s

FAILED (failures=1)
```

## Run on the list

Expected: exit 0. Actual: exit 0.

```text
0 problem(s) in free-courses-kk.md
```
