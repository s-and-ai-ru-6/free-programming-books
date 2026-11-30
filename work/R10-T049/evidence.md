# R10-T049 evidence (2026-11-30)

Source commit: `20b8e06ef6acaf2c3c2886faa498984d90cb008e` (the issue pins b4c4cc40; this is the organisation fork's main)
Tools: Python 3.9.6, curl 8.7.1 (x86_64-apple-darwin26.0) libcurl/8.7.1 (SecureTransport) LibreSSL/3.3.6 zlib/1.2.12 nghttp2/1.69.0

## Input

- line 12: `* [C programming in Kannada](https://youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb) - script kiddie`
- line 13: `* [Complete C Language Course in KANNADA](https://youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik) - The Coding Class: Yuvaraj Madha`
- line 18: `* [CSS in Kannada (ಕನ್ನಡದಲ್ಲಿ) - Beginner to Advanced.](https://youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD) - DEBUG CODING`

## Findings

| Resource (line) | Claim | Evidence |
|---|---|---|
| C programming in Kannada (12) | playlist page opens without sign-in | https://www.youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb, 200, 37 videos listed |
| Complete C Language Course in KANNADA (13) | same | https://www.youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik, 200, 33 videos listed |
| CSS in Kannada (18) | same | https://www.youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD, 200, 37 videos listed |

No catalogue change: no access note is needed. Not verified: playback of each individual video.

## Access requirements (rechecked 2026-11-30)

| Official resource (line) | Authentication | Registration | Payment | Environment |
|---|---|---|---|---|
| https://www.youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb (12) | not required to open the page | not required to open the page | no members-only marker found; no payment was asked | plain HTTPS request (Python urllib), no cookies or account |
| https://www.youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik (13) | not required to open the page | not required to open the page | no members-only marker found; no payment was asked | plain HTTPS request (Python urllib), no cookies or account |
| https://www.youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD (18) | not required to open the page | not required to open the page | no members-only marker found; no payment was asked | plain HTTPS request (Python urllib), no cookies or account |

Not tested: video playback, the YouTube mobile app, regional or age restrictions. The marker search covers only the playlist page, not each video.

## Self-test

Expected: exit 0. Actual: exit 0.

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

## Self-test with one expectation deliberately broken (`rows], [(3,` to `rows], [(4,`, temporary copy)

Expected: nonzero exit. Actual: exit 1.

```text
.F
======================================================================
FAIL: test_parse_keeps_line_numbers (__main__.SelfTest)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private<tmp>/tools/course_checks/r10-t049.py", line 54, in test_parse_keeps_line_numbers
    self.assertEqual([(r["line"], r["title"], r["creator"]) for r in rows], [(4, "ಕನ್ನಡ", "A")])
AssertionError: Lists differ: [(3, 'ಕನ್ನಡ', 'A')] != [(4, 'ಕನ್ನಡ', 'A')]

First differing element 0:
(3, 'ಕನ್ನಡ', 'A')
(4, 'ಕನ್ನಡ', 'A')

- [(3, 'ಕನ್ನಡ', 'A')]
?   ^

+ [(4, 'ಕನ್ನಡ', 'A')]
?   ^


----------------------------------------------------------------------
Ran 2 tests in 0.000s

FAILED (failures=1)
```

## Run on the list

Expected: exit 0. Actual: exit 0.

```text
selected entries found: 3/3
line 12 | C programming in Kannada | https://youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb
line 13 | Complete C Language Course in KANNADA | https://youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik
line 18 | CSS in Kannada (ಕನ್ನಡದಲ್ಲಿ) - Beginner to Advanced. | https://youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD
```

## Live check

Expected: report only. Actual: exit 0.

```text
selected entries found: 3/3
line 12 | C programming in Kannada | https://youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb
line 13 | Complete C Language Course in KANNADA | https://youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik
line 18 | CSS in Kannada (ಕನ್ನಡದಲ್ಲಿ) - Beginner to Advanced. | https://youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD
12 200 playlist public without sign-in https://www.youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb
13 200 playlist public without sign-in https://www.youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik
18 200 playlist public without sign-in https://www.youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD
```
