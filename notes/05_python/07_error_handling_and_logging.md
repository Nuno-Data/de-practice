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

## Deep Dive

**Errors are information that must reach the right person**

A good design gets each failure to whoever can act on it. A bad row goes to the data owner. A wrong configuration goes to the developer, before anything runs. A temporary outage goes to the retry logic. An error that is logged and ignored goes to nobody, and later it becomes a wrong number in a meeting.

**Catch what you can handle**

except Exception around a whole job says that you do not know what can go wrong. Catch specific types, around the smallest block, and only if you have something useful to do: retry, replace, quarantine, add context, or translate. Otherwise let it rise. A top-level handler that logs, marks the run as failed and exits with a nonzero code is right. The exit code matters: schedulers look at it. A script that catches everything and prints an error ends with code 0, and the orchestrator shows green.

**Bare except is worse than it looks**

It also catches SystemExit and KeyboardInterrupt, so your program cannot be stopped properly.

**Chaining and context**

raise LoadError(f"batch {id}") from error keeps both: the business meaning and the technical cause. Without from, the original still appears as context in most cases. With from None you hide it deliberately. Never replace a detailed error by raise Exception("failed").

**else and finally**

Put only the risky line in try. Code in else runs if there was no exception, and is not covered by the except. This prevents catching an error from the wrong line. A return in finally silently discards an exception. Avoid it.

**Row-level errors**

For large inputs, failing on the first bad row is too strict, and skipping silently is too loose. Collect rejects with line number, reason and a safe extract. Compare the reject rate with a threshold. Balance: read equals loaded plus rejected. Store rejects where they can be fixed and replayed.

**Logging is for someone who was not there**

At 3 a.m., a colleague needs to know which run, which input, what was attempted, how far it got and what to do. So log the start with parameters and code version, milestones with counts and durations, decisions such as skipped because already processed, and the end with a summary. Do not log each row. Do not log secrets, tokens or complete personal records: logs are copied, indexed and kept.

**Levels with meaning**

| Level | Meaning |
|---|---|
| DEBUG | Detail for development |
| INFO | Normal milestones |
| WARNING | Unexpected but handled |
| ERROR | An operation failed |
| CRITICAL | The service cannot continue |

If warnings are never read, they are noise. Each WARNING should be something that you would want to count.

**Structured logs**

JSON lines with fields such as run_id, table and rows can be searched and aggregated: all runs with more than 1 percent rejects last week. Keep field names consistent. Add the run ID to every line through a context or adapter, so that logs of one run can be collected across services.

**The logging module, properly**

Create a logger per module with getLogger(__name__). Configure handlers once, in the entry point, not in libraries. Pass arguments, logger.info("loaded %d", n), so formatting happens only if needed. Use logger.exception inside except to include the traceback. Duplicate lines usually mean that handlers were added twice.

**Assertions are not validation**

Python can run with assertions disabled, so do not use them to check external data or security. Use them for internal assumptions and tests.

**The green failure**

```python
import subprocess, sys

bad = "try:\n    1/0\nexcept Exception as e:\n    print('error', e)"
good = "import sys\ntry:\n    1/0\nexcept ZeroDivisionError as e:\n    print('error', e, file=sys.stderr)\n    sys.exit(1)"
for code in (bad, good):
    print(subprocess.run([sys.executable, "-c", code], capture_output=True).returncode)
```

**Output:** 0, then 1. The scheduler sees the first as a success.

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

## Interview Answers in Depth

**How do you handle errors in a pipeline?**

**Strong answer:** I classify them: retry transient ones with limits, quarantine bad rows below a threshold, fail early on configuration and stop publication when correctness is at risk. I catch specific exceptions, preserve causes, exit nonzero, and balance counts. Alerts go to an owner with context.

**Trap:** wrapping everything in try and except and logging.

**What do you log in a production job?**

**Strong answer:** Run ID, parameters, code version, input boundaries, counts per step, durations, rejects, output location and final status, as structured logs. Not secrets or personal data. I log decisions and milestones rather than rows, and use metrics for numbers I want to alert on.

**A job is green every day but stopped loading data. How is that possible?**

**Strong answer:** An exception may be swallowed, the exit code may be 0, the input may be empty and treated as normal, a filter may exclude everything, or the state may say that nothing is new. I would check counts and freshness, then add checks that fail on unexpected emptiness.

## Links

- Error Handling, Retries and Dead Letters
- Monitoring, Alerting and SLAs
