# Working with APIs

## Summary

Reliable API ingestion handles **authentication, timeouts, pagination, rate limits, retries and changing schemas**.

## Key Concepts

| Status | Typical response |
|---|---|
| 200 to 299 | Process success |
| 400 | Fix the request |
| 401 or 403 | Check authentication or permission |
| 404 | Check the resource |
| 429 | Wait and respect Retry-After |
| 500 to 599 | Retry when safe |

- Use cursors for changing datasets when supported
- Set connect and read timeouts
- Use idempotency keys for repeatable writes where supported

## Deep Dive

**You are a guest**

The API belongs to someone with limits, incidents and other clients. Good client code is identified, authenticated, patient, cacheable and easy to stop. This is also self-interest: polite clients are blocked less often.

**Anatomy of a dependable call**

Reuse a session, so that connections are kept open. Set connect and read timeouts, always, because several libraries wait for ever by default. Send only the needed fields and filters. Check the status. Check the content type, because an error page may be HTML with status 200. Parse into a validated model. Record duration, status and size.

**Status codes as decisions**

| Code | Decision |
|---|---|
| 2xx | Validate and continue |
| 304 | Use the cached copy |
| 400, 422 | Our request is wrong, do not retry |
| 401 | Refresh the credential once |
| 403 | Permission, stop |
| 404 | May be normal: deleted or never existed |
| 409 | Conflict, read the state |
| 429 | Slow down, honor Retry-After |
| 5xx | Retry if safe |

Treating 404 as an error can stop a pipeline because someone deleted a customer. Treating it always as empty can hide a wrong URL. Decide per endpoint.

**Safe and idempotent methods**

GET should change nothing, so it can be retried. PUT and DELETE should have the same effect when repeated. POST usually creates something each time. For POST, use an idempotency key if offered: the server returns the first result for a repeated key. Without it, after a timeout, look for the object before creating again.

**Concurrency with a limit**

For many small calls the time is mostly waiting, so threads or async help. A semaphore limits simultaneous calls, and a rate limiter limits calls per second. They are different: 10 simultaneous calls of 50 ms each make 200 calls per second. Share the limiter across workers.

**Authentication flows**

API keys are simple and long-lived. OAuth client credentials give short tokens for services. Authorization code is for acting on behalf of a user. Tokens expire in the middle of long jobs, so refresh before expiry and handle one 401. Store secrets in a secret manager, inject them at run time, and remove them from logs, URLs, exceptions and recorded test fixtures.

**Pagination loops that never end**

A bug on the server may return the same cursor again. Protect the loop with a maximum number of pages and a check that the cursor changes. Also protect against an empty page in the middle: some APIs filter after paging, so an empty page does not mean the end.

**Caching and conditional requests**

ETag and If-None-Match let the server answer 304 without a body. For reference data this saves time and quota. Decide the maximum age you accept.

**Testing without the network**

Put HTTP behind a small client with your own interface. Unit tests use a fake with realistic responses, including errors, slow replies, malformed bodies and repeated cursors. A few contract tests call the real sandbox on a schedule to detect changes. Recorded responses are useful, but become outdated and may contain personal data.

**Server-side request risks**

If a URL comes from user input, your service may be used to reach internal addresses. Allow only known hosts, and do not follow redirects blindly.

**Observe**

Track success rate, latency percentiles, retries, remaining quota and records per call. A falling quota warns you before the failure.

**Guard the pagination loop**

```python
def fetch_all(fetch, max_pages=100):
    rows, cursor, seen = [], None, set()
    for _ in range(max_pages):
        page, cursor = fetch(cursor)
        rows += page
        if cursor is None:
            return rows
        if cursor in seen:
            raise RuntimeError("cursor repeated")
        seen.add(cursor)
    raise RuntimeError("too many pages")

good = {None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}
print(fetch_all(good.get))
bad = {None: ([1], "a"), "a": ([2], "a")}
try:
    fetch_all(bad.get)
except RuntimeError as error:
    print(error)
```

**Output:** [1, 2], even with an empty page in the middle, then cursor repeated

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| API endpoint | API Gateway | API Gateway, Apigee |
| Scheduled call | EventBridge Scheduler with Lambda | Cloud Scheduler with Cloud Run |
| Secrets | Secrets Manager | Secret Manager |
| Buffer results | SQS, Kinesis | Pub/Sub |

## Examples

**Call a local test API**

```python
import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"items": [1, 2]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
try:
    with urlopen(f"http://127.0.0.1:{server.server_port}", timeout=5) as response:
        print(response.status, json.load(response)["items"])
finally:
    server.shutdown()
    server.server_close()
```

**Output:** 200 [1, 2]

**Follow cursor pages**

```python
pages = {None: ([1, 2], "a"), "a": ([3], None)}

def fetch(cursor):
    return pages[cursor]

def items():
    cursor = None
    while True:
        rows, cursor = fetch(cursor)
        yield from rows
        if cursor is None:
            break

print(list(items()))
```

**Output:** [1, 2, 3]

**Choose whether and how long to retry**

```python
import random

def delay(status, attempt, retry_after=None):
    if status == 429 and retry_after is not None:
        return float(retry_after)
    if status == 429 or 500 <= status < 600:
        return random.uniform(0, min(60, 2 ** attempt))
    return None

print(delay(429, 1, "5"), delay(400, 1), 0 <= delay(503, 3) <= 8)
```

**Output:** 5.0 None True. Retry-After can also be a date.

**Build a safe query string**

```python
from urllib.parse import urlencode

print(urlencode({"city": "Vila Real", "updated_after": "2026-01-01T00:00:00Z"}))
```

**Output:** city=Vila+Real&updated_after=2026-01-01T00%3A00%3A00Z

**Read a token from the environment**

```text
import os
from urllib.request import Request

request = Request(
    "https://api.example.com/orders",
    headers={"Authorization": f"Bearer {os.environ['API_TOKEN']}"},
)
```

## Common Pitfalls

- Having no timeout
- Retrying every status
- Saving a cursor before its page is loaded
- Logging authorization headers
- Skipping records when offset pages change

## Interview Questions

**1. How do you handle rate limits?**

Respect server guidance, control concurrency and use backoff with jitter.

**2. Offset or cursor pagination?**

Cursors are usually safer for changing data when supported.

**3. How do you resume an ingestion?**

Persist progress atomically after durable loading, and make reprocessing safe.

## Interview Answers in Depth

**Write a robust function to fetch all records from a paginated API.**

**Strong answer:** I use a session with timeouts, loop on the cursor with protection against repeats and a page limit, retry only transient errors with backoff and Retry-After, validate each page, and yield records so the caller controls memory. I checkpoint outside the function. I ask about rate limits, deletes and consistency before coding.

**Trap:** while True without any guard or timeout.

**How do you speed up 100,000 calls that take 300 ms each?**

**Strong answer:** Sequentially that is over 8 hours. First I look for a bulk endpoint or a filter. Then bounded concurrency: with 20 in flight, about 25 minutes, if the rate limit of about 67 per second is allowed. I use threads or async, a shared limiter and idempotent storage.

**How do you handle an expired token in the middle of a job?**

**Strong answer:** I refresh proactively before expiry, with a lock so only one worker does it. On a 401 I refresh once and retry the request once. If it fails again, I stop, because it is a permission problem.

## Links

- API Ingestion
- Secrets Management
