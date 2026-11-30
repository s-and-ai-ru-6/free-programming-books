# R10-T034 verification

Inputs are the [Telugu catalogue](../../courses/free-courses-te.md) and the
[valid](../../tools/course_checks/fixtures/r10-t034/valid.md) and
[invalid](../../tools/course_checks/fixtures/r10-t034/invalid.md) fixtures.
The last two commands run against a temporary copy using the invalid
fixture as the catalogue and as the valid self-test fixture.

Tool versions

- Python 3.9.6
- git version 2.55.0

Catalogue baseline commit `20b8e06ef6acaf2c3c2886faa498984d90cb008e`.

## Catalogue placement

`python3 tools/course_checks/r10-t034.py`

Expected exit 0. All three placements pass at source lines 37, 38 and 43.

Actual exit 0.

```text
courses/free-courses-te.md
line 37: OK Android https://www.youtube.com/watch?v=7ZLKpN8vXLo
line 38: OK Android https://www.youtube.com/playlist?list=PLeCpoxUq3EhmgHp7KI-Ih3X2PcNYRtC5y
line 43: OK Angular https://www.youtube.com/watch?v=9MxS8oNlnMM
0 error(s)
```

## Offline fixture assertions

`python3 tools/course_checks/r10-t034.py --self-test`

Expected exit 0. Both fixture assertions pass.

Actual exit 0.

```text
test_misplaced_entry_and_repeated_heading (__main__.PlacementTests) ... ok
test_valid_categories (__main__.PlacementTests) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

## Misplaced entry and repeated heading

`python3 tools/course_checks/r10-t034.py`

Expected exit 1. The playlist is misplaced at line 7 and the second Android heading is at line 10.

Actual exit 1.

```text
courses/free-courses-te.md
line 3: OK Android https://www.youtube.com/watch?v=7ZLKpN8vXLo
line 7: misplaced https://www.youtube.com/playlist?list=PLeCpoxUq3EhmgHp7KI-Ih3X2PcNYRtC5y (found Angular, expected Android)
line 8: OK Angular https://www.youtube.com/watch?v=9MxS8oNlnMM
line 10: repeated heading Android (first at line 1)
2 error(s)
```

## Deliberate self-test assertion failure

`python3 tools/course_checks/r10-t034.py --self-test`

Expected exit 1. The valid fixture assertion fails after substituting the invalid fixture in a temporary copy.

Actual exit 1.

```text
test_misplaced_entry_and_repeated_heading (__main__.PlacementTests) ... ok
test_valid_categories (__main__.PlacementTests) ... FAIL

======================================================================
FAIL: test_valid_categories (__main__.PlacementTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "tools/course_checks/r10-t034.py", line 77, in test_valid_categories
    self.assertEqual(errors, 0)
AssertionError: 2 != 0

----------------------------------------------------------------------
Ran 2 tests in 0.000s

FAILED (failures=1)
```

## Resource subjects

- PythonLife’s video is an Android development course in Telugu. [Course page](https://www.youtube.com/watch?v=7ZLKpN8vXLo)
- Sai Gopi’s playlist covers beginner Android app development with Android Studio. [Playlist](https://www.youtube.com/playlist?list=PLeCpoxUq3EhmgHp7KI-Ih3X2PcNYRtC5y) · [Creator’s Android Studio setup lesson](https://www.youtube.com/watch?v=SO_41qUmf2o)
- TeluguTechSteps’ video introduces the Angular framework in Telugu. [Course page](https://www.youtube.com/watch?v=9MxS8oNlnMM)

The video subjects were checked using YouTube’s indexed metadata. The
playlist subject was checked using its YouTube title and the creator’s lesson.
The existing categories match the subjects.
