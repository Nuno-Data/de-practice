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

## Links

- Idempotency and Reprocessing
- Cloud Run and Cloud Run functions
