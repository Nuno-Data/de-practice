# Lambda and EventBridge

## Summary

Lambda runs short event-driven code. EventBridge routes events and schedules work. Design for **duplicates, retries, concurrency and partial failure**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Lambda function | Event handler |
| Reserved concurrency | Limit and reserve executions |
| Event source mapping | Poll supported sources |
| EventBridge bus and rule | Receive and route events |
| EventBridge Scheduler | Timed invocation |
| DLQ or destination | Failure handling |

- Keep durable state outside the function
- Return partial batch failures where supported

## Deep Dive

**What Lambda is good for**

Short, stateless, event-driven: validate a file, start a job, enrich an event, call an API. Up to 15 minutes, 10 GB memory, 6 MB synchronous payload, 512 MB to 10 GB of /tmp. Data of 200 MB with Polars works well. 20 GB joins do not. The boundary with numbers is the answer.

**Memory is also CPU**

CPU grows with memory, about one vCPU at 1,769 MB. A function at 512 MB taking 12 s costs 6 GB-s. At 1,792 MB taking 3.4 s it costs about 6 GB-s, and is three times faster. So more memory may be free. Use power tuning.

**Execution environment**

Init (cold start) then invocations, reused sequentially. Code outside the handler runs once per environment: create clients there. Global mutable state leaks between invocations: a list that grows is a classic bug. SnapStart and provisioned concurrency reduce cold start.

**Concurrency**

Each environment handles one event. Concurrency = rate x duration: 100 per second x 2 s = 200. Account limit default 1,000 per region shared by all functions: one function can starve others. Reserved concurrency guarantees and caps. Maximum concurrency on SQS event source protects the downstream.

**Invocation types**

Synchronous: caller handles errors. Asynchronous (S3, SNS, EventBridge): two retries by default, then DLQ or destination, up to 6 hours. Poll-based (SQS, Kinesis, DynamoDB streams): batch, with partial batch response. Knowing who retries in which case is the core of reliability questions.

**SQS settings**

Visibility timeout at least six times the function timeout. Max receive count then DLQ. ReportBatchItemFailures, otherwise one bad message repeats the other nine. DLQ needs an alarm and a redrive procedure.

**Idempotency**

Conditional put of the event ID with status and expiry, stored result returned for repeats. Powertools has it ready. Beware the window: crashed after the side effect before the status. Use an idempotent side effect too.

**EventBridge**

Bus, rules matching JSON patterns, up to five targets per rule, archive and replay, schema registry, cross-account. At least once, no order. Pipes connects source to target with filter and enrichment, without glue code. Scheduler has time zones, one-time schedules and retry.

**S3 to SQS to Lambda**

Better than S3 directly to Lambda: buffering, control, DLQ, replay. Prevent loops: output to another bucket or prefix, since writing to the trigger prefix starts itself endlessly and costs real money. Recursive loop detection covers some services.

**Packaging**

Zip 250 MB unzipped, containers up to 10 GB. Pandas and PyArrow are big, AWS layers exist. Pin versions. Build on Linux for the right architecture.

**Monitoring**

Errors, throttles, duration p95 against timeout, iterator age, async event age, DLQ depth. Structured logs with event ID. Log retention set, since default is never expire.

**More memory for equal cost**

```python
def gb_seconds(mb, seconds):
    return round(mb / 1024 * seconds, 2)

print(gb_seconds(512, 12), gb_seconds(1792, 3.4))
```

**Output:** 6.0 5.95

**Global state leaks between invocations**

```python
seen = []

def handler(event):
    seen.append(event["id"])
    return len(seen)

def fixed(event):
    local = [event["id"]]
    return len(local)

print(handler({"id": 1}), handler({"id": 2}), fixed({"id": 1}), fixed({"id": 2}))
```

**Output:** 1 2 1 1

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Function | Lambda | Cloud Run functions |
| Event routing | EventBridge | Eventarc |
| Schedule | EventBridge Scheduler | Cloud Scheduler |

## Examples

**Python: idempotent Lambda-style handler**

```python
seen = set()

def handler(event, context=None):
    processed = 0
    for record in event["Records"]:
        if record["messageId"] not in seen:
            seen.add(record["messageId"])
            processed += 1
    return processed

event = {"Records": [{"messageId": "m1"}, {"messageId": "m1"}, {"messageId": "m2"}]}
print(handler(event))
```

**Output:** 2. Use durable state in production.

**Python: report partial batch failures**

```python
def handler(event, context=None):
    failures = []
    for record in event["Records"]:
        try:
            int(record["body"])
        except ValueError:
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}

print(handler({"Records": [{"messageId": "a", "body": "1"}, {"messageId": "b", "body": "bad"}]}))
```

**Output:** message b is returned as failed.

**Python: match an event pattern (simplified)**

```python
event = {"source": "shop", "detail-type": "order_created"}
pattern = {"source": ["shop"], "detail-type": ["order_created", "order_changed"]}
print(all(event[key] in values for key, values in pattern.items()))
```

**Output:** True

**Python: protect a database**

```python
connections, reserve, per_function = 100, 20, 4
print((connections - reserve) // per_function)
```

**Output:** 20 concurrent functions

## Common Pitfalls

- Opening unlimited database connections
- Assuming an event runs once
- Returning success when some records failed

## Interview Questions

**1. How do you make Lambda idempotent?**

Use stable event IDs, conditional durable state and safe side effects.

**2. What is partial batch response?**

Reporting failed records so successful ones need not be retried.

**3. EventBridge or SQS?**

EventBridge routes events. SQS buffers messages for consumers.

## Interview Answers in Depth

**Lambda processes SQS messages and some are processed many times. Why?**

**Strong answer:** Visibility timeout shorter than processing, one failed message repeating the batch, function timeout, or normal at-least-once delivery. I set timeouts, partial batch response, idempotency and DLQ.

**Follow-up: the DLQ grows. What do you do?** Classify errors, fix, redrive at a limited rate, verify idempotency.

**How do you stop Lambda from overloading a database?**

**Strong answer:** Maximum concurrency on the source, reserved concurrency, RDS Proxy, batching, queue buffering and timeouts with backoff.

**Trap:** raising database size only.

**When is Lambda the wrong tool?**

**Strong answer:** More than 15 minutes, large memory or shuffle, constant high load where containers are cheaper, or long connections. Then ECS, Batch, Glue or EMR.

## Links

- Idempotency and Reprocessing
- Cloud Run and Cloud Run functions
