# R10-T046 evidence (2026-11-30)

Source commit: `20b8e06ef6acaf2c3c2886faa498984d90cb008e` (the issue pins b4c4cc40; this is the organisation fork's main)
Tools: Python 3.9.6, curl 8.7.1 (x86_64-apple-darwin26.0) libcurl/8.7.1 (SecureTransport) LibreSSL/3.3.6 zlib/1.2.12 nghttp2/1.69.0

## Input

- line 3: `* [Kahvit näppikselle](https://www.aalto.fi/fi/podcastit/podcast-kahvit-nappikselle) - Aalto-yliopisto (podcast)`
- line 4: `* [Koodarikuiskaajan podcast](https://koodarikuiskaaja.simplecast.com) - Elisa Heikura (podcast)`
- line 5: `* [Koodia pinnan alla](https://koodiapinnanalla.fi) - Markus Hjort ja Yrjö Kari-Koskinen (podcast)`

## Findings

| Line | Source | Observed | Proposed |
|---|---|---|---|
| 3 | https://www.aalto.fi/fi/podcastit/kahvit-nappikselle | 301 redirect, confirmed in a browser, to the new address | https://www.aalto.fi/fi/podcastit/podcast-kahvit-nappikselle |
| 4 | https://koodarikuiskaaja.simplecast.com | 200 | unchanged |
| 5 | https://koodiapinnanalla.fi | connection reset (curl over http and https, urllib); browser navigation failed | unchanged, unverified |

curl without a browser User-Agent got 406 from aalto.fi; with one it got 301.

## Self-test

Expected: exit 0. Actual: exit 0.

```text
...
----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

## Self-test with one expectation deliberately broken (`"https://example.org/plain"),` to `"https://example.org/wrong"),`, temporary copy)

Expected: nonzero exit. Actual: exit 1.

```text
..F
======================================================================
FAIL: test_valid_and_unusual_urls (__main__.SelfTest)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private<tmp>/tools/course_checks/r10-t046.py", line 66, in test_valid_and_unusual_urls
    self.assertEqual([(r["line"], r["url"]) for r in rows], [
AssertionError: Lists differ: [(3, [16 chars].org/plain'), (4, 'https://example.org/a%20b%C[122 chars]sa')] != [(3, [16 chars].org/wrong'), (4, 'https://example.org/a%20b%C[122 chars]sa')]

First differing element 0:
(3, 'https://example.org/plain')
(3, 'https://example.org/wrong')

- [(3, 'https://example.org/plain'),
?                           ^^^^

+ [(3, 'https://example.org/wrong'),
?                           ^^^ +

   (4, 'https://example.org/a%20b%C3%B6'),
   (5, 'https://example.org/näppis'),
   (6, 'https://example.org/wiki/C_(kieli)'),
   (7, 'https://example.org/s?q=1&r=2#osa')]

----------------------------------------------------------------------
Ran 3 tests in 0.001s

FAILED (failures=1)
```

## Run on the list

Expected: exit 0. Actual: exit 0.

```text
selected entries found: 3/3
line 3 | Kahvit näppikselle | https://www.aalto.fi/fi/podcastit/podcast-kahvit-nappikselle
line 4 | Koodarikuiskaajan podcast | https://koodarikuiskaaja.simplecast.com
line 5 | Koodia pinnan alla | https://koodiapinnanalla.fi
```

## Live check

Expected: report only. Actual: exit 0.

```text
selected entries found: 3/3
line 3 | Kahvit näppikselle | https://www.aalto.fi/fi/podcastit/podcast-kahvit-nappikselle
line 4 | Koodarikuiskaajan podcast | https://koodarikuiskaaja.simplecast.com
line 5 | Koodia pinnan alla | https://koodiapinnanalla.fi
3 200 https://www.aalto.fi/fi/podcastit/podcast-kahvit-nappikselle
4 200 https://koodarikuiskaaja.simplecast.com
5 UNVERIFIED (keep link): <urlopen error [Errno 54] Connection reset by peer> https://koodiapinnanalla.fi
```
