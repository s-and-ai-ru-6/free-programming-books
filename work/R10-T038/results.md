# R10-T038 verification

The [named file](../../books/free-programming-books-en.md) contains zero
external resource bullets in the pinned snapshot and the organization fork
baseline. Its first local pointer, at line 8, leads to the
[catalogue by programming language](../../books/free-programming-books-langs.md#L237).
The first three external resources there are at lines 239, 240 and 245.
The [pinned named file](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/books/free-programming-books-en.md)
and [pinned linked list](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/books/free-programming-books-langs.md#L237)
have the same selected rows.

- Fixture inputs: [index](../../tools/course_checks/fixtures/r10-t038/index.md), [valid Unicode and links](../../tools/course_checks/fixtures/r10-t038/valid.md), and [malformed Markdown](../../tools/course_checks/fixtures/r10-t038/malformed.md).
- Rules: [formatting](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/docs/CONTRIBUTING.md#formatting) and [alphabetical order](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/docs/CONTRIBUTING.md#alphabetical-order).

## Tool versions

- Python 3.9.6
- git version 2.55.0

Catalogue baseline commit `20b8e06ef6acaf2c3c2886faa498984d90cb008e`.

## Catalogue formatting

`python3 tools/course_checks/r10-t038.py`

Expected exit 0. The index links and three selected external resources pass their formatting and ordering checks.

Actual exit 0.

```text
books/free-programming-books-en.md
line 3: [Index] All — #all
line 8: [All] English, By Programming Language — free-programming-books-langs.md
line 9: [All] English, By Subject — free-programming-books-subjects.md
0 error(s)
0 direct resource bullets; checking the first linked catalogue.
books/free-programming-books-langs.md
line 10: [Index] ABAP — #abap
line 11: [Index] Ada — #ada
line 239: [ABAP] SAP AWS Technical Documentation — https://aws.amazon.com/sap/docs/
line 240: [ABAP] SAP Code Style Guides - Clean ABAP — https://github.com/SAP/styleguides/blob/master/clean-abap/CleanABAP.md
line 245: [Ada] A Guide to Ada for C and C++ Programmers — https://www.cs.uni.edu/~mccormic/4740/guide-c2ada.pdf
0 error(s)
```

## Offline self-test

`python3 tools/course_checks/r10-t038.py --self-test`

Expected exit 0. All three fixtures pass, including exact Unicode and Markdown destination comparisons.

Actual exit 0.

```text
test_historical_index_pointers (__main__.FixtureTests) ... ok
test_malformed_heading_order_spacing_and_link (__main__.FixtureTests) ... ok
test_valid_unicode_and_markdown_links (__main__.FixtureTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## Malformed catalogue

`python3 tools/course_checks/r10-t038.py`

Expected exit 1. The linked input reports a wrong heading level at line 7, a bullet gap and sort inversion at line 11, and a malformed link at line 16.

Actual exit 1.

```text
books/free-programming-books-en.md
line 3: [Index] All — #all
line 8: [All] English, By Programming Language — free-programming-books-langs.md
line 9: [All] English, By Subject — free-programming-books-subjects.md
0 error(s)
0 direct resource bullets; checking the first linked catalogue.
books/free-programming-books-langs.md
line 3: [Index] ABAP — #abap
line 4: [Index] Ada — #ada
line 9: [ABAP] Onetwo — https://example.org/onetwo
line 11: [ABAP] One two — https://example.org/one-two
line 7: ABAP must be a level-three heading (###)
line 11: expected consecutive bullets under ABAP
line 11: 'One two' sorts before 'Onetwo' in ABAP
line 16: malformed Markdown resource bullet under Ada
4 error(s)
```

## Deliberate self-test assertion failure

`python3 tools/course_checks/r10-t038.py --self-test`

Expected exit 1. Substituting the malformed file for the valid fixture causes the valid Unicode and Markdown test to fail.

Actual exit 1.

```text
test_historical_index_pointers (__main__.FixtureTests) ... ok
test_malformed_heading_order_spacing_and_link (__main__.FixtureTests) ... ok
test_valid_unicode_and_markdown_links (__main__.FixtureTests) ... FAIL

======================================================================
FAIL: test_valid_unicode_and_markdown_links (__main__.FixtureTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "tools/course_checks/r10-t038.py", line 138, in test_valid_unicode_and_markdown_links
    self.assertEqual(errors, [])
AssertionError: Lists differ: ['line 7: ABAP must be a level-three headi[166 chars]Ada'] != []

First list contains 4 additional elements.
First extra element 0:
'line 7: ABAP must be a level-three heading (###)'

+ []
- ['line 7: ABAP must be a level-three heading (###)',
-  'line 11: expected consecutive bullets under ABAP',
-  "line 11: 'One two' sorts before 'Onetwo' in ABAP",
-  'line 16: malformed Markdown resource bullet under Ada']

----------------------------------------------------------------------
Ran 3 tests in 0.000s

FAILED (failures=1)
```
