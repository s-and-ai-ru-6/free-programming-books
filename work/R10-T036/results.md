# R10-T036 verification

- Corrected input: [Turkish catalogue](../../books/free-programming-books-tr.md#L30).
- Original input: [category excerpt from lines 30–36](catalogue-before.md).
- Fixtures: [valid rows](../../tools/course_checks/fixtures/r10-t036/valid.md), [malformed rows](../../tools/course_checks/fixtures/r10-t036/malformed.md) and [unusual URL characters](../../tools/course_checks/fixtures/r10-t036/url-characters.md).

## Tool versions

- Python 3.9.6
- git version 2.55.0
- macOS 27.2.1

Baseline commit `20b8e06ef6acaf2c3c2886faa498984d90cb008e`.

The macOS sandbox profile `(version 1) (allow default) (deny network*)`
denied a socket connection to localhost with `PermissionError: [Errno 1] Operation not permitted`.

## Manual link verification

Timed requests ran sequentially against the two PDF URLs and both schemes for
the author's profile. Both PDFs ultimately returned HTTP 200 with content type
`application/pdf`. The question bank's first request timed out following an
archive storage redirect, and the bounded retry succeeded. The two PDF URLs
were retained. [Question bank](https://ia601404.us.archive.org/34/items/algoritma-ve-programlama-soru-bankasi/algoritma-ve-programlama-soru-bankas%C4%B1.pdf) · [Lecture notes](https://ia601404.us.archive.org/12/items/algoritma-ve-programlamaya-giris-ders-notlari/Algoritma%20ve%20Programlamaya%20Giri%C5%9F%20Ders%20Notlar%C4%B1.pdf)

HTTP and HTTPS each returned HTTP 200 with the same title, `Prof. Dr. Ibrahim
Kucukkoc`. The author credit now uses HTTPS on the same host, following the
catalogue's same-content HTTPS preference. [Original profile](http://ikucukkoc.baun.edu.tr) · [HTTPS profile](https://ikucukkoc.baun.edu.tr) · [Contribution rules](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/docs/CONTRIBUTING.md#guidelines)

## Corrected catalogue

`python3 tools/course_checks/r10-t036.py`

Expected exit 0. The two PDFs and the linked author pass at source lines 32 and 33.

Actual exit 0.

```text
books/free-programming-books-tr.md
line 32: OK Algoritma ve Programlama Soru Bankası (PDF) https://ia601404.us.archive.org/34/items/algoritma-ve-programlama-soru-bankasi/algoritma-ve-programlama-soru-bankas%C4%B1.pdf
line 33: OK Algoritma ve Programlamaya Giriş Ders Notları (PDF) https://ia601404.us.archive.org/12/items/algoritma-ve-programlamaya-giris-ders-notlari/Algoritma%20ve%20Programlamaya%20Giri%C5%9F%20Ders%20Notlar%C4%B1.pdf
line 33: OK linked author İbrahim Küçükkoç https://ikucukkoc.baun.edu.tr
0 error(s)
```

## Self-test

`python3 tools/course_checks/r10-t036.py --self-test`

Expected exit 0. All three fixture assertions pass.

Actual exit 0.

```text
test_malformed_rows (__main__.FixtureTests) ... ok
test_unusual_url_characters_are_preserved (__main__.FixtureTests) ... ok
test_valid_catalogue_rows (__main__.FixtureTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## Self-test with networking denied

`/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' python3 tools/course_checks/r10-t036.py --self-test`

Expected exit 0. The same three fixtures pass with networking disabled.

Actual exit 0.

```text
test_malformed_rows (__main__.FixtureTests) ... ok
test_unusual_url_characters_are_preserved (__main__.FixtureTests) ... ok
test_valid_catalogue_rows (__main__.FixtureTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## Malformed catalogue input

`/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' python3 tools/course_checks/r10-t036.py`

Expected exit 1. The checker reports malformed Markdown at line 3 and invalid URL escapes and missing author credit at line 4.

Actual exit 1.

```text
books/free-programming-books-tr.md
line 3: Algoritma ve Programlama Soru Bankası: malformed Markdown PDF entry
line 4: Algoritma ve Programlamaya Giriş Ders Notları: invalid book URL 'https://example.org/notes%ZZ.pdf'
line 4: Algoritma ve Programlamaya Giriş Ders Notları: expected linked credit for İbrahim Küçükkoç
3 error(s)
```

## Deliberate self-test assertion failure

`/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' python3 tools/course_checks/r10-t036.py --self-test`

Expected exit 1. Substituting the malformed fixture for the valid fixture makes the valid-row assertion fail.

Actual exit 1.

```text
test_malformed_rows (__main__.FixtureTests) ... ok
test_unusual_url_characters_are_preserved (__main__.FixtureTests) ... ok
test_valid_catalogue_rows (__main__.FixtureTests) ... FAIL

======================================================================
FAIL: test_valid_catalogue_rows (__main__.FixtureTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "tools/course_checks/r10-t036.py", line 105, in test_valid_catalogue_rows
    self.assertEqual(check(source), (expected, 0))
AssertionError: Tuples differ: (['line 3: Algoritma ve Programlama Soru Bankası:[242 chars]], 3) != (['line 5: OK Algoritma ve Programlama Soru Banka[432 chars]], 0)

First differing element 0:
['line 3: Algoritma ve Programlama Soru Bankası:[238 chars]koç']
['line 5: OK Algoritma ve Programlama Soru Banka[428 chars].tr']

Diff is 984 characters long. Set self.maxDiff to None to see it.

----------------------------------------------------------------------
Ran 3 tests in 0.001s

FAILED (failures=1)
```
