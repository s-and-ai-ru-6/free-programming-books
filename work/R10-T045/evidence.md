# R10-T045 evidence (2026-11-30)

Source commit: `20b8e06ef6acaf2c3c2886faa498984d90cb008e` (the issue pins b4c4cc40; this is the organisation fork's main)
Tools: Python 3.9.6, curl 8.7.1 (x86_64-apple-darwin26.0) libcurl/8.7.1 (SecureTransport) LibreSSL/3.3.6 zlib/1.2.12 nghttp2/1.69.0

## Input

- line 8: `* [XI_Computer_Science_Part_I](https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf) - SCERT (PDF)`
- line 9: `* [XI_Computer_Science_Part_II](https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf) - SCERT (PDF)`
- line 10: `* [XII_Computer_Science_Part_I](https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf) - SCERT (PDF)`

## Findings

| Source URL (line) | Field | Observed | Proposed |
|---|---|---|---|
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf (8) | url | HEAD 200 | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf (8) | format (PDF) | Content-Type application/pdf | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf (8) | title (XI_Computer_Science_Part_I) | cover page: XI, കമ്പ്യൂട്ടർ സയൻസ് ഭാഗം - I (Computer Science Part I); same class and part | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf (8) | creator (SCERT) | cover and page 2: State Council of Educational Research and Training (SCERT), Kerala | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf (9) | url | HEAD 200 | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf (9) | format (PDF) | Content-Type application/pdf | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf (9) | title (XI_Computer_Science_Part_II) | cover page: XI, കമ്പ്യൂട്ടർ സയൻസ് ഭാഗം - II (Computer Science Part II); same class and part | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf (9) | creator (SCERT) | cover and page 2: State Council of Educational Research and Training (SCERT), Kerala | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf (10) | url | HEAD 200 | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf (10) | format (PDF) | Content-Type application/pdf | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf (10) | title (XII_Computer_Science_Part_I) | cover page: XII, കമ്പ്യൂട്ടർ സയൻസ് ഭാഗം - I (Computer Science Part I); same class and part | no change |
| https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf (10) | creator (SCERT) | cover and page 2: State Council of Educational Research and Training (SCERT), Kerala | no change |

No catalogue change: nothing observed proves an entry wrong. The three PDFs were downloaded and pages 1-3 viewed (209, 190 and 274 pages; sizes match the HEAD results). The covers print the titles in Malayalam, dated 2019; the catalogue's English titles with underscores describe the same books, so they were left as they are.

## Self-test

Expected: exit 0. Actual: exit 0.

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

## Self-test with one expectation deliberately broken (`["missing format"]` to `["wrong"]`, temporary copy)

Expected: nonzero exit. Actual: exit 1.

```text
F.
======================================================================
FAIL: test_missing_fields_fail (__main__.SelfTest)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private<tmp>/tools/course_checks/r10-t045.py", line 58, in test_missing_fields_fail
    self.assertEqual([(r["line"], problems(r)) for r in rows], [
AssertionError: Lists differ: [(3, [23 chars]4, ['missing format']), (5, ['missing title'])[23 chars]s'])] != [(3, [23 chars]4, ['wrong']), (5, ['missing title']), (6, ['u[14 chars]s'])]

First differing element 1:
(4, ['missing format'])
(4, ['wrong'])

  [(3, ['missing creator']),
-  (4, ['missing format']),
+  (4, ['wrong']),
   (5, ['missing title']),
   (6, ['url is not https'])]

----------------------------------------------------------------------
Ran 2 tests in 0.000s

FAILED (failures=1)
```

## Run on the list

Expected: exit 0. Actual: exit 0.

```text
selected entries found: 3/3
line 8 | XI_Computer_Science_Part_I | SCERT | PDF | ok
line 9 | XI_Computer_Science_Part_II | SCERT | PDF | ok
line 10 | XII_Computer_Science_Part_I | SCERT | PDF | ok
```

## Live check

Expected: report only. Actual: exit 0.

```text
selected entries found: 3/3
line 8 | XI_Computer_Science_Part_I | SCERT | PDF | ok
line 9 | XI_Computer_Science_Part_II | SCERT | PDF | ok
line 10 | XII_Computer_Science_Part_I | SCERT | PDF | ok
8 200 application/pdf 6791652 https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf
9 200 application/pdf 6996220 https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf
10 200 application/pdf 23815651 https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf
```
