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

## Links

- API Ingestion
- Secrets Management
