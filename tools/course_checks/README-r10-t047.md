# R10-T047 checker

List: `books/free-programming-books-sv.md`

## Selected entries

- line 13: `* [C-programmering](https://sv.wikibooks.org/wiki/C-programmering) - Wikibooks`
- line 18: `* [Programmera spel i C++ för nybörjare](https://sv.wikibooks.org/wiki/Programmera_spel_i_C%2B%2B_f%C3%B6r_nyb%C3%B6rjare) - Wikibooks`
- line 23: `* [Pro Git](https://git-scm.com/book/sv/v2) - (HTML) *( :construction: in process)*`

## What it does

Labels: success, success-get-fallback (HEAD refused, GET worked), forbidden (403), missing (404/410), rate-limited (429), http-error, timeout, dns-failure, connection-error. HEAD first, GET only if HEAD returns 405 or 501. Only a manually confirmed `missing` is recommended for removal. Self-test fixtures are a local server on 127.0.0.1 and a mocked DNS error. `--live` checks the three entries sequentially with a 15 s timeout.

## Run

```bash
python3 tools/course_checks/r10-t047.py --self-test
python3 tools/course_checks/r10-t047.py
```
