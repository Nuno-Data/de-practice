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

## Deep Dive

**Classify before you react**

An error message is not a decision. The decision comes from its class: will trying again help, is the input wrong, is the code wrong, or is the environment wrong? Systems that retry everything waste time and hide bugs. Systems that retry nothing wake people for a one-second network problem.

| Class | Example | Action |
|---|---|---|
| Transient | Timeout, 503, deadlock | Retry with backoff |
| Throttled | 429 | Wait as told, reduce the rate |
| Bad data | Invalid amount | Quarantine the record |
| Bad request | Wrong parameter | Stop and fix |
| Permission | 403 | Stop and alert |
| Bug | Null reference | Stop and fix |
| Correctness at risk | Count mismatch | Do not publish |

**Retry mathematics**

If one attempt fails with probability 10 percent and failures are independent, three attempts fail with 0.1 percent. Retries look magical. But in an outage failures are not independent: everyone fails together, and everyone retries. Three layers that each retry three times multiply into 27 requests for one operation. Retry at one layer, usually the one that understands whether it is safe.

**Backoff and jitter**

Waiting longer after each failure gives the dependency time to recover. Without randomness, a thousand clients that failed together will return together, at 1, 2 and 4 seconds. Jitter spreads them. Also set a total time limit, so that retries cannot extend a task beyond its useful deadline.

**Timeouts everywhere**

A call without a timeout can hang for ever and hold a connection, a worker and a lock. Set connect and read timeouts, and make the outer limit larger than the sum of the inner attempts. Pass the remaining time down, so that work stops when nobody waits for it.

**Circuit breaker**

After repeated failures, stop calling for a while and fail immediately. Then allow a few trial calls. This protects the dependency and frees your workers. In pipelines, the equivalent is stopping the stage and alerting, instead of sending a million records to a dead-letter queue because a database is down.

That last example is important. If every record fails, the problem is not the records. Quarantining them all converts one outage into a million items of manual work. Use a threshold: below it, quarantine. Above it, stop.

**Dead letters need a life after death**

A dead-letter queue is useful only if each message keeps the original payload or a safe reference, the error, attempts, source position, time and code version, and if someone owns it. Define who looks, how quickly, how to fix and replay, and when items expire. Alert on the age of the oldest item, not only on the count. Protect it, since it may contain personal data.

**Replay is dangerous**

Replaying messages after a fix can break order, apply an old update over a newer one, or repeat effects. Check versions on apply, replay at a limited rate, try a small sample first, and make sure the cause is really gone.

**Partial failure**

In a batch of 500, 3 fail. Rolling back all is simple and can block progress for ever when one record is always bad: a poison message. Accepting 497 requires per-record tracking. Choose by meaning: for an order with its lines, all or nothing. For independent events, accept the good ones.

**Fail loudly, with context**

Say what was attempted, for which run and record, with which input and what to do next. Preserve the original cause. Never log secrets or complete personal records. Catching an exception, logging it and continuing is the most common way to get wrong data with a green status.

**Degrade deliberately**

If enrichment is unavailable, maybe publish without it and mark the field as missing. If the exchange rate service is down, maybe use yesterday's rate with a flag. These are business decisions, so make them in advance and make them visible in the data.

**Test failures on purpose**

Inject timeouts, bad records, duplicate deliveries and crashes between steps. A recovery path that has never been executed should be assumed not to work.

**Retry multiplication and thresholds**

```python
layers, attempts = 3, 3
print(attempts ** layers, round(0.1 ** 3, 4))

def decide(failed, total, limit=0.02):
    return "stop" if failed / total > limit else "quarantine"

print(decide(5, 1000), decide(1000, 1000))
```

**Output:** 27 0.001, then quarantine stop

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

## Interview Answers in Depth

**How do you design retries?**

**Strong answer:** I classify errors and retry only transient ones, at one layer, with exponential backoff, jitter, an attempt limit and a total deadline. The operation must be idempotent. I respect Retry-After, use a circuit breaker for persistent failures, and monitor the retry rate, because rising retries are an early warning.

**Trap:** retry three times on any exception.

**What goes to a dead-letter queue and what happens next?**

**Strong answer:** Records that fail for their own reasons after the allowed attempts, with payload, reason, attempts, position and version. An owner reviews them by age, fixes the cause and replays a sample, then the rest, safely. If many fail at once, I stop the pipeline instead, because it is a systemic problem.

**One bad record blocks the whole stream. Solve it.**

**Strong answer:** It is a poison message. I limit attempts for that record, move it to quarantine with context, continue, and alert. If order per key matters, I may need to hold that key's later messages. Then I fix validation or code and replay.

## Links

- Error Handling and Logging
- Data Incidents and Root Cause Analysis
