# R10-T023 duplicate checker

Run from the repository root with Python 3:

```sh
python3 tools/course_checks/r10-t023.py
python3 tools/course_checks/r10-t023.py --self-test
```

The default scan is deliberately limited to these assigned Markdown entries in
`books/free-programming-books-cs.md`:

- Bash očima Bohdana Milara — `http://i.iinfo.cz/files/root/k/bash_ocima_bohdana_milara.pdf`
- Systémové programování v jazyce C# — `https://phoenix.inf.upol.cz/esf/ucebni/sysprog.pdf`
- Moderní programování objektových aplikací v C++ — `https://akela.mendelu.cz/~xvencal2/CPP/opora.pdf`

It reports exact URLs and conservative matches after lowercasing the host,
removing a default port, and dropping one trailing slash from a non-root path.
Scheme, query parameters, fragments, path case, and other path details remain
significant. Every report includes the source line number. Normalized matches
are candidates for human review; the checker never edits or removes a link.

`--self-test` uses only `tools/course_checks/fixtures/r10-t023-self-test.md`. It verifies exact matches,
normalization, distinct fragments, distinct query-dependent resources, and
retained line numbers. Any failed assertion exits non-zero.
