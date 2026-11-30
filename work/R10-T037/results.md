# R10-T037 verification

- [Catalogue input](../../courses/free-courses-km.md#L11)
- [Markdown fixture](../../tools/course_checks/fixtures/r10-t037/catalogue.md)
- [HTTP and transport fixtures with expected outcomes](../../tools/course_checks/fixtures/r10-t037/http-cases.json)

## Tool versions

- Python 3.9.6
- git version 2.55.0

Catalogue baseline commit `20b8e06ef6acaf2c3c2886faa498984d90cb008e`.

## Catalogue row selection

`python3 tools/course_checks/r10-t037.py`

Expected exit 0. The three assigned playlists appear at lines 13, 18 and 19.

Actual exit 0.

```text
courses/free-courses-km.md
line 13: ចំនេះដឹងទូទៅ — https://youtube.com/playlist?list=PLB5U9f77LXqL-IC2MAoaKl1tJOuiQZbZQ
line 18: Flutter food ordering app — https://youtube.com/playlist?list=PL9nDNu0HsFZk6qC7nfhdYbnB-B9wyfKV9
line 19: Flutter UI — https://youtube.com/playlist?list=PLVY9IbkulBUiKDrT5BFcMKXxtk4b0IJIX
```

## Offline self-test

`python3 tools/course_checks/r10-t037.py --self-test`

Expected exit 0. All three tests pass, including 13 exact classification and request-sequence comparisons.

Actual exit 0.

```text
test_catalogue_scope_and_line_numbers (__main__.FixtureTests) ... ok
test_head_survives_redirect (__main__.FixtureTests) ... ok
test_probe_cases (__main__.FixtureTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
HEAD 200: expected http_success, actual http_success (HEAD 200)
HEAD 403: expected forbidden, actual forbidden (HEAD 403)
HEAD 404: expected missing_unconfirmed, actual missing_unconfirmed (HEAD 404)
HEAD 410: expected missing_unconfirmed, actual missing_unconfirmed (HEAD 410)
HEAD 429: expected rate_limited, actual rate_limited (HEAD 429)
HEAD 405 then GET 200: expected get_fallback_success, actual get_fallback_success (HEAD 405, GET 200)
HEAD 501 then GET 200: expected get_fallback_success, actual get_fallback_success (HEAD 501, GET 200)
HEAD 405 then GET 429: expected rate_limited, actual rate_limited (HEAD 405, GET 429)
Socket read timeout: expected timeout, actual timeout (HEAD timeout)
Wrapped connection timeout: expected timeout, actual timeout (HEAD timeout)
Wrapped DNS failure: expected dns_failure, actual dns_failure (HEAD dns_failure)
Wrapped connection error: expected network_error, actual network_error (HEAD network_error)
HEAD 503: expected http_error, actual http_error (HEAD 503)
```

## Deliberate self-test assertion failure

`python3 tools/course_checks/r10-t037.py --self-test`

Expected exit 1. Changing the first fixture's expected label to forbidden in a temporary copy makes the HTTP 200 assertion fail.

Actual exit 1.

```text
test_catalogue_scope_and_line_numbers (__main__.FixtureTests) ... ok
test_head_survives_redirect (__main__.FixtureTests) ... ok
test_probe_cases (__main__.FixtureTests) ...
======================================================================
FAIL: test_probe_cases (__main__.FixtureTests) (case='HEAD 200')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "tools/course_checks/r10-t037.py", line 142, in test_probe_cases
    self.assertEqual((label, attempts), (case["label"], case["attempts"]))
AssertionError: Tuples differ: ('http_success', ['HEAD 200']) != ('forbidden', ['HEAD 200'])

First differing element 0:
'http_success'
'forbidden'

- ('http_success', ['HEAD 200'])
+ ('forbidden', ['HEAD 200'])

----------------------------------------------------------------------
Ran 3 tests in 0.001s

FAILED (failures=1)
HEAD 403: expected forbidden, actual forbidden (HEAD 403)
HEAD 404: expected missing_unconfirmed, actual missing_unconfirmed (HEAD 404)
HEAD 410: expected missing_unconfirmed, actual missing_unconfirmed (HEAD 410)
HEAD 429: expected rate_limited, actual rate_limited (HEAD 429)
HEAD 405 then GET 200: expected get_fallback_success, actual get_fallback_success (HEAD 405, GET 200)
HEAD 501 then GET 200: expected get_fallback_success, actual get_fallback_success (HEAD 501, GET 200)
HEAD 405 then GET 429: expected rate_limited, actual rate_limited (HEAD 405, GET 429)
Socket read timeout: expected timeout, actual timeout (HEAD timeout)
Wrapped connection timeout: expected timeout, actual timeout (HEAD timeout)
Wrapped DNS failure: expected dns_failure, actual dns_failure (HEAD dns_failure)
Wrapped connection error: expected network_error, actual network_error (HEAD network_error)
HEAD 503: expected http_error, actual http_error (HEAD 503)
```

## Live and playlist page verification

The pre-edit `--live` run exited 0. The live checker reported HEAD 200 on
all three links. A separate sequential GET inspection followed the redirects
from `youtube.com` to `www.youtube.com` and found playlist metadata for all
three URLs. Each request used a five-second socket timeout.

| Catalogue line | Live check | Playlist page evidence | Catalogue action |
| --- | --- | --- | --- |
| 13 | `http_success` (HEAD 200) | [General Knowledge](https://www.youtube.com/playlist?list=PLB5U9f77LXqL-IC2MAoaKl1tJOuiQZbZQ). The page reported one unavailable video hidden within the playlist. | Keep the Khmer title and playlist URL. |
| 18 | `http_success` (HEAD 200) | [Flutter food ordering app](https://www.youtube.com/playlist?list=PL9nDNu0HsFZk6qC7nfhdYbnB-B9wyfKV9). | Keep the title and playlist URL. |
| 19 | `http_success` (HEAD 200) | [Flutter UI](https://www.youtube.com/playlist?list=PLVY9IbkulBUiKDrT5BFcMKXxtk4b0IJIX). Both the page title and playlist metadata show this title. | Replace `Flutter UI Speed Code` with `Flutter UI` and keep the playlist URL. |

The title correction follows the [contribution rules for titles](https://github.com/EbookFoundation/free-programming-books/blob/b4c4cc4040b614d2aca81ad5f2bcd92ed3d422ec/docs/CONTRIBUTING.md#titles).
