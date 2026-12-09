# Dataflow and Apache Beam

## Summary

Apache Beam defines batch and streaming pipelines. Dataflow runs supported Beam pipelines as a **managed distributed service**.

## Key Concepts

| Concept | Purpose |
|---|---|
| PCollection | Distributed collection |
| Transform | Processing step |
| Window | Finite stream group |
| Trigger | When to emit |
| Watermark | Event-time progress |
| Side input | Extra lookup data |

- Dataflow also provides templates and SQL options where supported
- Streaming jobs need update, drain and recovery plans

## Deep Dive

**Four questions of Beam**

What is computed (transforms). Where in event time (windows). When in processing time is it emitted (triggers, watermark). How do refinements relate (discard or accumulate). If you can answer these for a pipeline, you know its behavior. They are the standard interview structure.

**Model**

PCollection is an immutable distributed collection, bounded or unbounded. ParDo applies a function per element. GroupByKey shuffles. Combine aggregates with partial results, hence prefer Combine over GroupByKey followed by a sum: partial sums are calculated before the shuffle and hot keys suffer less.

**Fusion**

Dataflow joins steps into one stage to avoid serialization. Side effect: a step producing a million elements from one file, followed by slow calls, remains in a single worker's bundle. Insert Reshuffle to break fusion and spread. A famous practical trick.

**Bundles and retry**

Elements are processed in bundles. If one element fails, the entire bundle is retried. In batch, after 4 failures the job fails. In streaming it retries forever, blocking the watermark. One bad record can stall a stream for days. Therefore catch errors in the DoFn and send bad records to a dead-letter output by a side output. Very frequent interview item.

**Exactly once and side effects**

Inside Dataflow each record counts once in state. But your HTTP call in a DoFn may execute several times, by retry or speculative execution. External writes must be idempotent.

**Watermark**

Estimate that all events up to time T have arrived. With Pub/Sub it is heuristic. Windows close when the watermark passes, plus allowed lateness. An idle source or stuck record stops it. Metrics: data freshness (age of watermark) and system latency. If freshness grows while CPU is low, look for a stuck element or external call.

**Streaming Engine and autoscaling**

State and shuffle move out of workers, so scaling is quicker. Set max workers, or cost follows traffic without limit. At-least-once mode reduces cost if duplicates are tolerable.

**Update, drain, cancel**

Update replaces code keeping state, if the graph is compatible (stable step names). Drain stops reading and finishes windows. Cancel loses buffered data. Give transforms explicit names from the beginning, because generated names change and make the update incompatible.

**Templates**

Flex templates package a pipeline as container with parameters. Google provides templates for common movements: use them before writing code.

**Hot keys**

One key is processed by one worker at a time. Remedies: Combine with fanout, salted key, filter or separate. Dataflow logs detected hot keys.

**Dataflow or Spark?**

Dataflow: streaming with event time, serverless, unified code, Beam portability. Spark: team knowledge, lakehouse ecosystems, ML. SQL in BigQuery is simpler than both for many batch tasks.

**One bad record must not stop the bundle**

```python
def parse(x):
    return int(x)

def safe(bundle):
    good, bad = [], []
    for x in bundle:
        try:
            good.append(parse(x))
        except ValueError as e:
            bad.append((x, type(e).__name__))
    return good, bad

print(safe(["1", "x", "3"]))
```

**Output:** ([1, 3], [('x', 'ValueError')])

**Combine moves less than group**

```python
workers = [["a"] * 1000 + ["b"] * 10, ["a"] * 2000]
grouped = sum(len(w) for w in workers)
combined = sum(len(set(w)) for w in workers)
print(grouped, combined)
```

**Output:** 3010 3. Elements shuffled by grouping first, and partial counts shuffled by combining first.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed stream processing | Managed Service for Apache Flink | Dataflow |
| Batch transformation | Glue, EMR | Dataflow, Spark |

## Examples

**Python: map, filter and group idea**

```python
events = [("Porto", 20), ("Porto", 30), ("Lisbon", -1)]
totals = {}
for city, amount in events:
    if amount >= 0:
        totals[city] = totals.get(city, 0) + amount
print(totals)
```

**Output:** {'Porto': 50}

**Python: five-minute windows**

```python
from collections import Counter

events = [0, 120, 299, 300, 420]
print(Counter(second // 300 * 300 for second in events))
```

**Output:** 3 events in window 0 and 2 in window 300

**Python: side output for bad records**

```python
good, bad = [], []
for value in ["1", "x", "3"]:
    try:
        good.append(int(value))
    except ValueError:
        bad.append(value)
print(good, bad)
```

**Output:** [1, 3] ['x']

**Apache Beam**

```text
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions

options = PipelineOptions(runner="DirectRunner")
with beam.Pipeline(options=options) as pipeline:
    (
        pipeline
        | beam.Create(["porto", "lisbon"])
        | beam.Map(str.upper)
        | beam.Map(print)
    )
```

## Common Pitfalls

- Keeping unbounded state
- Calling an external API for every element
- Stopping a stream without considering drain or recovery

## Interview Questions

**1. Beam or Dataflow?**

Beam is the programming model. Dataflow is a managed runner.

**2. What is a side input?**

Additional data available to a transform.

**3. What is a watermark?**

An estimate of event-time completeness.

## Interview Answers in Depth

**A Dataflow streaming job has growing latency. What do you check?**

**Strong answer:** Data freshness and system latency by step, backlog, workers at maximum, CPU, errors and retries, hot keys, external service time, stuck watermark. I mitigate by raising the maximum or bypassing the slow step, then fix: dead letter, batching calls, Reshuffle, salting.

**Trap:** only adding workers.

**Explain windows, triggers and watermarks.**

**Strong answer:** A window groups by event time. The watermark estimates completeness. Triggers decide when to emit: early for speed, on time, late for corrections. Allowed lateness limits state, and the sink must accept updates if accumulating.

**Follow-up: what happens to later data?** It is dropped and counted, or sent to a side output.

**How do you deploy a new version without losing data?**

**Strong answer:** Update with compatibility check, or run a second job on a new subscription or snapshot, compare, switch, then drain the old. Never cancel with unfinished windows.

## Links

- Stream Processing: Kafka Streams, Flink, Spark
- Windowing: Tumbling, Sliding, Session
