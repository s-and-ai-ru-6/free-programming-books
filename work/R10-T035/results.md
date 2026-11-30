# R10-T035 verification

- Baseline input: [original Dutch catalogue](catalogue-before.md).
- Corrected input: [Dutch catalogue](../../casts/free-podcasts-screencasts-nl.md).
- Fixtures: [valid](../../tools/course_checks/fixtures/r10-t035/valid.md), [missing creator](../../tools/course_checks/fixtures/r10-t035/missing-creator.md), and [English show in Dutch section](../../tools/course_checks/fixtures/r10-t035/english-in-dutch.md).
- [Publisher and platform evidence](metadata.md).

## Tool versions

- Python 3.9.6
- git version 2.55.0

Baseline commit `20b8e06ef6acaf2c3c2886faa498984d90cb008e`.

## Corrected catalogue

`python3 tools/course_checks/r10-t035.py`

Expected exit 0. CodeKlets passes all four field checks at line 3.

Actual exit 0.

```text
casts/free-podcasts-screencasts-nl.md
line 3: OK CodeKlets title, URL, creator credit and format
0 error(s)
```

## Self-test

`python3 tools/course_checks/r10-t035.py --self-test`

Expected exit 0. All three fixtures match their expected results.

Actual exit 0.

```text
test_english_podcast_in_dutch_section (__main__.MetadataTests) ... ok
test_missing_creator_credit (__main__.MetadataTests) ... ok
test_valid_metadata (__main__.MetadataTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## Original catalogue

`python3 tools/course_checks/r10-t035.py`

Expected exit 1. Line 3 reports title, URL, and creator-credit discrepancies. Line 4 reports the misplaced English podcast.

Actual exit 1.

```text
casts/free-podcasts-screencasts-nl.md
line 3: CodeKlets title is 'Code Klets', expected 'CodeKlets'
line 3: CodeKlets URL is 'https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu?si=bc273e44deae4584', expected 'https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu'
line 3: CodeKlets creator credit is 'Bernard, Jonny, Kishen, Pauline, Wouter & Saber', expected 'Ivo, Kishen, Saber, Pauline, Bernard, Johnny & Wouter'
line 4: Towards Data Science belongs in the English catalogue
4 error(s)
```

## Missing required creator credit

`python3 tools/course_checks/r10-t035.py`

Expected exit 1. The checker reports missing creator credit at line 3.

Actual exit 1.

```text
casts/free-podcasts-screencasts-nl.md
line 3: CodeKlets missing creator credit
1 error(s)
```

## Deliberate self-test assertion failure

`python3 tools/course_checks/r10-t035.py --self-test`

Expected exit 1. Replacing the valid fixture with the missing-creator fixture causes the valid-metadata assertion to fail.

Actual exit 1.

```text
test_english_podcast_in_dutch_section (__main__.MetadataTests) ... ok
test_missing_creator_credit (__main__.MetadataTests) ... ok
test_valid_metadata (__main__.MetadataTests) ... FAIL

======================================================================
FAIL: test_valid_metadata (__main__.MetadataTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "tools/course_checks/r10-t035.py", line 89, in test_valid_metadata
    self.assertEqual(check(source), (["line 3: OK CodeKlets title, URL, creator credit and format"], 0))
AssertionError: Tuples differ: (['line 3: CodeKlets missing creator credit'], 1) != (['line 3: OK CodeKlets title, URL, creator credit and format'], 0)

First differing element 0:
['line 3: CodeKlets missing creator credit']
['line 3: OK CodeKlets title, URL, creator credit and format']

- (['line 3: CodeKlets missing creator credit'], 1)
+ (['line 3: OK CodeKlets title, URL, creator credit and format'], 0)

----------------------------------------------------------------------
Ran 3 tests in 0.001s

FAILED (failures=1)
```
