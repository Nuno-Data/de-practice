# Error Handling and Logging

## Summary

Good error handling separates **expected bad data, temporary failures and programming errors**. Logs should help someone understand what happened without exposing secrets.

## Key Concepts

| Situation | Response |
|---|---|
| Invalid row | Reject or quarantine with a reason |
| Temporary service failure | Limited retry |
| Invalid configuration | Fail early |
| Programming error | Surface it and fix it |

- Use specific exception types
- Preserve causes with raise ... from ...
- Include a run ID and useful context in logs

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Logs and alerts | CloudWatch | Cloud Logging, Cloud Monitoring |
| Failed messages | SQS dead-letter queue | Pub/Sub dead-letter topic |
| Traces | X-Ray | Cloud Trace |

## Examples

**Quarantine bad rows**

```python
def parse(rows):
    good, bad = [], []
    for number, row in enumerate(rows, start=1):
        try:
            good.append({"id": int(row["id"])})
        except (KeyError, ValueError) as error:
            bad.append({"line": number, "reason": type(error).__name__})
    return good, bad

print(parse([{"id": "1"}, {"id": "x"}, {}]))
```

**Output:** one good row, then ValueError on line 2 and KeyError on line 3

**Preserve a cause**

```python
class LoadError(Exception):
    pass

try:
    try:
        int("bad")
    except ValueError as error:
        raise LoadError("could not load row") from error
except LoadError as error:
    print(error, type(error.__cause__).__name__)
```

**Output:** could not load row ValueError

**Write structured logs**

```python
import io, json, logging

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "run_id": getattr(record, "run_id", None),
        })

stream = io.StringIO()
handler = logging.StreamHandler(stream)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("pipeline")
logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger.info("loaded %d rows", 25, extra={"run_id": "r1"})
print(stream.getvalue().strip())
```

**Output:** {"level": "INFO", "message": "loaded 25 rows", "run_id": "r1"}

**Log an exception with its traceback**

```python
import io, logging

stream = io.StringIO()
logger = logging.getLogger("errors")
logger.addHandler(logging.StreamHandler(stream))
try:
    1 / 0
except ZeroDivisionError:
    logger.exception("calculation failed")
print("Traceback" in stream.getvalue())
```

**Output:** True

## Common Pitfalls

- Using a bare except
- Logging an error and silently continuing
- Logging passwords, tokens or personal data
- Retrying invalid data

## Interview Questions

**1. When should a pipeline fail?**

When correctness, required dependencies or safe recovery cannot be ensured.

**2. What is a dead-letter queue?**

A place for messages that could not be processed after the allowed attempts.

**3. What makes a log useful?**

A clear event, severity, time, run ID and relevant safe context.

## Links

- Error Handling, Retries and Dead Letters
- Monitoring, Alerting and SLAs
