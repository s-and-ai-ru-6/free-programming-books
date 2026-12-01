# Course Checkers

## R10-T033 — Duplicate URL Detection

### Purpose

The R10-T033 checker scans the Danish programming-books catalogue for
possible duplicate URLs. It reports candidates for manual review and
does not delete or modify catalogue entries.

### File checked

Default file:

books/free-programming-books-da.md

### Requirements

- Python 3.9 or later
- No third-party Python packages
- No internet connection required

### Run the checker

From the repository root:

python3 tools/course_checks/r10-t033.py

To scan another Markdown file:

python3 tools/course_checks/r10-t033.py --file work/R10-T033/fixtures/duplicates.md

### Run offline tests

python3 tools/course_checks/r10-t033.py --self-test

The self-tests cover:

- Exact duplicate URLs
- Safe URL normalization
- Different query parameters
- Different meaningful fragments
- Different paths
- Reserved percent-encoding

### Detection rules

1. Exact duplicates are URLs whose text is identical.
2. Conservative normalization compares URLs after lowercasing
   the scheme and hostname and normalizing percent-encoded
   unreserved characters.
3. Query parameters are preserved.
4. Fragments are preserved.
5. Paths are preserved.
6. Reserved percent-encoded characters are not decoded.

### Limitations and review policy

A matching URL does not prove that two catalogue entries describe
the same resource. Different titles or authors may refer to separate
resources hosted on the same page.

Every reported candidate must be manually reviewed.

A failed network request alone is not evidence that a resource is dead.
The checker makes no network requests and never removes catalogue links.
