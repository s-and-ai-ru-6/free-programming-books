# Khmer course link results (R10-T037)

Run from the repository root with Python 3.

```sh
python3 tools/course_checks/r10-t037.py
python3 tools/course_checks/r10-t037.py --self-test
python3 tools/course_checks/r10-t037.py --live
```

The default command lists the assigned entries and their source line numbers.
The self-test uses local fixtures and simulated HTTP responses and exceptions.
The optional live command probes only the following rows in
`courses/free-courses-km.md`, one at a time, with a five-second socket timeout.

| Category | Assigned playlist |
| --- | --- |
| Computer Science | [ចំនេះដឹងទូទៅ](https://youtube.com/playlist?list=PLB5U9f77LXqL-IC2MAoaKl1tJOuiQZbZQ) |
| Flutter | [Flutter food ordering app](https://youtube.com/playlist?list=PL9nDNu0HsFZk6qC7nfhdYbnB-B9wyfKV9) |
| Flutter | [Flutter UI Speed Code](https://youtube.com/playlist?list=PLVY9IbkulBUiKDrT5BFcMKXxtk4b0IJIX), now titled Flutter UI |

| Label | Meaning |
| --- | --- |
| `http_success` | HEAD returned 2xx |
| `get_fallback_success` | HEAD returned 405 or 501 and GET returned 2xx |
| `forbidden` / `rate_limited` | HTTP 403 / 429 |
| `missing_unconfirmed` | HTTP 404 or 410, requiring manual verification |
| `timeout` / `dns_failure` | Request timed out / hostname resolution failed |
| `http_error` / `network_error` | Other HTTP / transport failure |

The live command reports the method and result for each attempt. A 2xx status
can come from a generic YouTube page. Before recommending removal, open the
exact playlist in a browser, follow any redirects, and record evidence that the
playlist itself is missing. The checker performs no catalogue edits.

Exit status `1` indicates a failed assertion, a missing or duplicate assigned
row, or a live result requiring attention. Exit status `2` indicates a usage or
input error. [Verification evidence](../../../work/R10-T037/results.md)
