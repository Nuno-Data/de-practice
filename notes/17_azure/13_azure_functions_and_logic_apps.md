# Azure Functions and Logic Apps

## Summary

Azure Functions runs **code on events**. Logic Apps runs **designed workflows with connectors**. Both are glue, not engines for heavy data.

## Key Concepts

| Item | Purpose |
|---|---|
| Trigger | Starts the function: HTTP, timer, queue, blob, Event Hubs |
| Binding | Input or output without client code |
| Durable Functions | Stateful orchestration in code |
| Flex Consumption | Recommended serverless plan, Linux |
| Premium and Dedicated | Warm or reserved instances |
| Logic Apps Consumption | Pay per action |
| Logic Apps Standard | Runs on reserved plan |

**Timeouts checked at Microsoft Learn**

- Consumption: 5 minutes default, 10 maximum. Flex and Premium: 30 minutes default, no enforced maximum
- An HTTP function has at most 230 seconds to respond on any plan
- Linux Consumption retires on 30 September 2028

## Deep Dive

**What a function host does**

A scale controller watches the trigger source: queue length, unread events, HTTP load. It adds or removes instances. Each instance runs several executions at once. So a module-level variable is shared by some executions and lost at any moment. Put state outside. Create clients once per instance, not in each call: opening a new HTTP or database connection per event uses up ports (SNAT exhaustion) and connections.

**Plans**

Consumption: scales to zero, cold start, 10 minutes maximum. On Linux it retires in September 2028. Flex Consumption: scales to zero, network integration, choice of memory, always-ready instances, per-function scaling, Linux only. Premium: pre-warmed, no cold start, network. Dedicated: with other web apps. Container Apps: container hosting. For a new data function: Flex, unless region or runtime is unsupported.

**Triggers and their guarantees**

Queue and Service Bus: at least once, lock and retry, then poison queue or dead letter. Event Hubs: at least once by partition batches, with checkpoint after the batch is delivered. If the function throws, Event Hubs continues to the next batch by default: the failing events are not retried unless you set a retry policy, and not dead-lettered. That surprises many. Catch and store bad events yourself. Blob: prefer Event Grid source, as polling may be late and miss under load. Timer: one instance runs, but a long run can collide with the next or be repeated at restart.

**The 230 seconds**

An HTTP answer must come within 230 seconds because of the load balancer, whatever the plan. Pattern: accept, write to a queue, return 202 with a status URL. Durable Functions offers it ready.

**Durable Functions**

Orchestrator code is replayed from its event history after each await. So it must be deterministic: no current time, random, or direct input and output. Use the context's clock and activities. Patterns: chain, fan-out and fan-in, async HTTP, monitor, human approval. Activities are at least once and so idempotent. Changing orchestrator code while old instances run breaks replay: version it, or let them finish.

**Scaling danger**

A function with 200 instances can destroy a database that accepts 100 connections. Limit maximum instances, per-function concurrency, batch size, and use a pool or queue. This is called back pressure. Protecting the downstream is a senior remark.

**Logic Apps**

Consumption: multitenant, pay per action. Standard: single tenant, more workflows in an app, network integration, local development. Strong with Office 365, SAP, approvals, notifications. Weak for loops with many rows, complex logic, version review of large JSON. Concurrency control and retry policies are per action. Cost grows with each action in a loop.

**Data engineering uses**

Good: validate a small file and start a pipeline, call an API with token and store JSON, send an alert, small enrichment, webhook receiver. Bad: transform gigabytes, long joins, many-hour orchestration. Then Databricks, Fabric or Data Factory.

**Security**

Function keys are shared secrets and not user identity: use Entra authentication, managed identity for bindings, Key Vault references, private endpoint, separate storage account, minimal roles.

**Observability**

Application Insights with sampling: sampled logs are incomplete, so do not count business events there. Correlation ID from trigger to output. Alert on poison messages, failures, duration and oldest message age.

**Orchestrator replay**

```python
history = {}
calls = []

def activity(name):
    if name not in history:
        calls.append(name)
        history[name] = f"{name}-done"
    return history[name]

def orchestrator(stop_after=None):
    for i, step in enumerate(["extract", "transform", "load"]):
        if stop_after == i:
            return "crash"
        activity(step)
    return "finished"

print(orchestrator(2), orchestrator(), calls)
```

**Output:** crash finished ['extract', 'transform', 'load']. After the crash finished steps come from history.

**Connections under scale out**

```python
instances, per_instance, db_limit = 60, 8, 200
print(instances * per_instance, db_limit // per_instance)
```

**Output:** 480 25. The database allows 200, so at most 25 instances.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Functions | Azure Functions | Lambda | Cloud Run functions |
| Code orchestration | Durable Functions | Step Functions, Lambda durable functions | Workflows |
| Low-code integration | Logic Apps | AppFlow, Step Functions | Application Integration |

## Examples

**Python: idempotent handler**

```python
done, loaded = set(), []

def handle(event):
    key = (event["blob"], event["etag"])
    if key in done:
        return "skipped"
    loaded.append(event["blob"])
    done.add(key)
    return "loaded"

e = {"blob": "orders.csv", "etag": "0x1"}
print(handle(e), handle(e), handle({"blob": "orders.csv", "etag": "0x2"}))
```

**Output:** loaded skipped loaded

**Python: retry delays**

```python
print([min(60, 2 ** attempt) for attempt in range(1, 8)])
```

**Output:** [2, 4, 8, 16, 32, 60, 60]

**Python: fan out, fan in**

```python
from concurrent.futures import ThreadPoolExecutor

def count_rows(file):
    return {"a": 10, "b": 20, "c": 30}[file]

with ThreadPoolExecutor(max_workers=3) as pool:
    print(sum(pool.map(count_rows, ["a", "b", "c"])))
```

**Output:** 60

**Python: blob trigger, programming model v2**

```text
import azure.functions as func

app = func.FunctionApp()

@app.blob_trigger(arg_name="blob", path="raw/orders/{name}", connection="LakeConnection", source="EventGrid")
def on_order_file(blob: func.InputStream):
    print(blob.name, blob.length)
```

## Common Pitfalls

- Long processing behind an HTTP call
- Handlers that are not idempotent
- Opening a database connection for each event
- No poison message handling

## Interview Questions

**1. Function, Logic App or Data Factory?**

Function for code, Logic App for connecting applications, Data Factory for moving and orchestrating data.

**2. What are Durable Functions?**

Functions with saved state, replayed from history, for chains, fan-out and waiting.

**3. How do you survive duplicates?**

A key for each event, stored with the result, and idempotent writes.

## Interview Answers in Depth

**An Event Hubs function failed on one bad event. What happens?**

**Strong answer:** Without a retry policy the batch is passed and the checkpoint moves, so events may be lost. I catch per event, send bad ones to storage with the reason, set retry for temporary errors, and make writes idempotent.

**Trap:** expecting a dead letter queue as in Service Bus.

**Why must an orchestrator be deterministic?**

**Strong answer:** It is run again from the start and answers are taken from history. If the code takes another path, history and code do not match.

**Follow-up: where do random values go?** In an activity, whose result is stored.

**Function or Data Factory to copy 2 TB nightly?**

**Strong answer:** Data Factory or Spark: parallel copy, restart, monitoring. A function could start it and react to the result.

## Links

- Sensors and Event-Driven Triggers
- Lambda and EventBridge
