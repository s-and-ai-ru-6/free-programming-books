# English book catalogue formatting check (R10-T038)

Run from the repository root with Python 3.

```sh
python3 tools/course_checks/r10-t038.py
python3 tools/course_checks/r10-t038.py --self-test
```

The file named in issue #25, `books/free-programming-books-en.md`, is a
historical index with two relative links and zero external resource entries.
The checker verifies the index and those links, then checks the first three
external resource bullets in its first linked catalogue,
`books/free-programming-books-langs.md`. The selected resources are:

| Section | Resource |
| --- | --- |
| ABAP | [SAP AWS Technical Documentation](https://aws.amazon.com/sap/docs/) |
| ABAP | [SAP Code Style Guides - Clean ABAP](https://github.com/SAP/styleguides/blob/master/clean-abap/CleanABAP.md) |
| Ada | [A Guide to Ada for C and C++ Programmers](https://www.cs.uni.edu/~mccormic/4740/guide-c2ada.pdf) |

The checker validates level-three headings, the relevant index anchors, blank
line spacing, bullet syntax, link targets, and alphabetical order within each
checked section. The report preserves Unicode titles and URL text and includes
one-based source line numbers. Both commands run offline.

The fixtures cover a valid index, valid multilingual resource bullets, and
malformed headings, spacing, ordering, and links. Exit status `1` indicates
a validation error or failed assertion. Exit status `2` indicates a usage or
input error. [Verification evidence](../../../work/R10-T038/results.md)
