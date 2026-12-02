# Error Handling, Retries and Dead Letters

## Summary

Handle failures according to their cause. **Retry temporary failures, quarantine bad data and stop when correctness is at risk**.

## Key Concepts

| Failure | Response |
|---|---|
| Timeout or overload | Limited retry with backoff and jitter |
| Bad record | Quarantine with reason |
| Invalid configuration | Stop and alert |
| Dependency unavailable | Retry, then degrade or stop |
| Failed quality check | Do not publish |

- A **dead-letter queue** stores messages that exceeded allowed attempts
- A **circuit breaker** temporarily stops calls to a failing dependency
- Reprocessing must be controlled and idempotent

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Dead-letter queue | SQS | Pub/Sub dead-letter topic |
| Retry orchestration | Step Functions, EventBridge | Workflows, Cloud Tasks |
| Alerts | CloudWatch | Cloud Monitoring |

## Examples

**Python: retry only temporary failures**

```python
import random, time

class TemporaryError(Exception):
    pass

def retry(operation, attempts=3, sleep=time.sleep):
    for attempt in range(attempts):
        try:
            return operation()
        except TemporaryError:
            if attempt == attempts - 1:
                raise
            sleep(random.uniform(0, min(30, 2 ** attempt)))

calls = 0
def unstable():
    global calls
    calls += 1
    if calls < 3:
        raise TemporaryError
    return "ok"

print(retry(unstable, sleep=lambda seconds: None), calls)
```

**Output:** ok 3

**Python: dead-letter after allowed attempts**

```python
messages = [{"id": 1, "value": "10", "attempts": 0}, {"id": 2, "value": "bad", "attempts": 0}]
results, dead_letters = [], []
while messages:
    message = messages.pop(0)
    try:
        results.append(int(message["value"]))
    except ValueError as error:
        message["attempts"] += 1
        message["reason"] = type(error).__name__
        (messages if message["attempts"] < 3 else dead_letters).append(message)
print(results, dead_letters)
```

**Output:** [10], and message 2 with 3 attempts and ValueError. Known invalid data can go straight to quarantine.

**Python: circuit breaker**

```python
class Breaker:
    def __init__(self, limit):
        self.failures, self.limit = 0, limit

    def call(self, operation):
        if self.failures >= self.limit:
            raise RuntimeError("circuit open")
        try:
            result = operation()
        except TimeoutError:
            self.failures += 1
            raise
        self.failures = 0
        return result

def failing():
    raise TimeoutError

breaker = Breaker(2)
for _ in range(3):
    try:
        breaker.call(failing)
    except Exception as error:
        print(type(error).__name__)
```

**Output:** TimeoutError, TimeoutError, RuntimeError. Production breakers also need a timed recovery state.

**SQL: enforce a reject threshold**

```sql
CREATE TABLE load_results (run_id TEXT, accepted INTEGER, rejected INTEGER);
INSERT INTO load_results VALUES ('r1', 98, 2), ('r2', 80, 20);
SELECT run_id, CASE WHEN 1.0 * rejected / (accepted + rejected) <= 0.05 THEN 'publish' ELSE 'stop' END AS decision
FROM load_results ORDER BY run_id;
```

**Result:** r1 publish, r2 stop

## Common Pitfalls

- Retrying every error forever
- Dropping rejected records
- Creating a dead-letter queue that nobody watches
- Replaying messages without fixing their cause

## Interview Questions

**1. Which errors should be retried?**

Temporary failures where repeating is safe.

**2. What belongs in a dead-letter record?**

Payload or safe reference, reason, attempts, source, time and version.

**3. Why add jitter?**

To prevent many clients retrying together.

## Links

- Error Handling and Logging
- Data Incidents and Root Cause Analysis
