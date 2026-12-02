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

## Links

- Stream Processing: Kafka Streams, Flink, Spark
- Windowing: Tumbling, Sliding, Session
