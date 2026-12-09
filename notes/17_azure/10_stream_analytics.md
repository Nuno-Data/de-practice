# Stream Analytics

## Summary

Azure Stream Analytics runs **continuous SQL-like queries on event streams** with windows, joins and reference data. Fabric Eventstream is the newer option to compare.

## Key Concepts

| Item | Meaning |
|---|---|
| Streaming unit | Compute capacity |
| Input | Event Hubs, IoT Hub, storage |
| Reference input | Slowly changing lookup data |
| TIMESTAMP BY | Uses event time |
| Late arrival policy | How late an event may be |
| Out-of-order policy | Reordering tolerance |
| Output | Storage, SQL, Cosmos DB, Event Hubs and others |

- Windows: tumbling, hopping, sliding, session, snapshot
- The Power BI output connector is announced to retire in October 2027
- No retirement of the whole service was found on Microsoft Learn on 2026-12-03. Check again

## Deep Dive

**What it is good at**

A continuous SQL query with managed state, checkpoints and scaling. A team that knows SQL can build a five-minute average, an alert, or a filter to the lake within a day, and has no cluster. Its limits: complex code, custom libraries, large state and lakehouse tables with merges. Then Spark Structured Streaming or Flink.

**Time**

Without TIMESTAMP BY the query uses arrival time: the result depends on the network and cannot be repeated. With TIMESTAMP BY, the engine builds a watermark from event times, the late arrival tolerance, and the out-of-order tolerance. Output of a window appears when the watermark passes its end. A silent partition can hold the watermark back, so results wait. The default late arrival is five seconds in common setups, so check yours. Larger tolerance means more complete and later results. Late events are adjusted or dropped, which is a business choice.

**Windows**

Tumbling: fixed, no overlap. Hopping: fixed, overlapping, so an event may be counted many times. Sliding: output when content changes, for "more than three in ten minutes". Session: gap of inactivity. Snapshot: same timestamp. Window end time is in System.Timestamp().

**Joins**

Stream to stream needs a time bound with DATEDIFF in the ON clause, otherwise state would grow forever. Stream to reference data has no time bound. Reference data from blob is refreshed on schedule by path pattern, and every version is used at the correct time. From SQL it may be periodic snapshot or delta query. Keep it small enough for memory.

**Parallel and compatibility level**

A job is fully parallel if the input partitions are aligned by the same key as the query and output. Then throughput grows with streaming units. A GROUP BY without the partition key forces a central step. Plan the key from producer to output. When SU utilization is high, say above 80 percent, state is growing: smaller windows, fewer keys, or more units.

**Delivery**

Processing inside is exactly once with checkpoints. Output is at least once for many targets, as after restart some results are written again. Some outputs support exactly once, such as ADLS with given configuration and Delta. For SQL and Cosmos DB use keys to upsert. Say "depends on the output".

**Restart choices**

Job start time: now, custom, or last stopped. Last stopped continues without a gap if events are still in retention. Choosing now after a fix creates a hole in data. Changing the query with state may require a restart that rebuilds state by reading past events for the window length.

**Errors**

Input deserialization errors are dropped or logged. Output errors may retry or drop. Set it explicitly and send bad events to a separate output, count them, alert.

**Fabric Eventstream**

Ingest, transform and route without code or with a SQL operator, to Eventhouse, lakehouse or other targets. Microsoft's guide maps Stream Analytics logic to it, and also lists cases in which to keep Stream Analytics, such as outputs not yet supported (Cosmos DB, Azure SQL). Compare also Spark Structured Streaming and real-time mode in Databricks.

**Testing**

Local testing in VS Code with sample files, expected result compared in CI. Include late, duplicate, empty, malformed and burst events.

**Watermark and late events**

```python
tolerance, watermark, out = 2, 0, []
for event, arrival in [(1, 1), (5, 5), (4, 6), (2, 7)]:
    watermark = max(watermark, event - tolerance)
    out.append((event, "late" if event < watermark else "ok"))
print(out)
```

**Output:** [(1, 'ok'), (5, 'ok'), (4, 'ok'), (2, 'late')]. Simplified watermark.

**Hopping windows count an event more than once**

```python
size, hop, event = 10, 5, 12
starts = [s for s in range(0, 30, hop) if s <= event < s + size]
print(starts)
```

**Output:** [5, 10]. Adding up hopping windows would count it twice.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Managed streaming SQL | Stream Analytics | Managed Service for Apache Flink | Dataflow SQL options, BigQuery continuous queries |
| Newer platform option | Fabric Eventstream | MSK and Flink | Pub/Sub and Dataflow |

## Examples

**SQL: tumbling window in DuckDB**

```sql
CREATE TABLE readings AS SELECT * FROM (VALUES (TIMESTAMP '2026-12-01 10:00:20', 'a', 20), (TIMESTAMP '2026-12-01 10:03:00', 'a', 30), (TIMESTAMP '2026-12-01 10:06:00', 'a', 50)) AS t(ts, device, temp);
SELECT strftime(time_bucket(INTERVAL '5 minutes', ts), '%H:%M') AS window_start, device, AVG(temp) AS avg_temp FROM readings GROUP BY 1, 2 ORDER BY 1;
```

**Result:** 10:00 a 25.0, 10:05 a 50.0

**SQL: join with reference data**

```sql
CREATE TABLE devices AS SELECT * FROM (VALUES ('a', 28), ('b', 60)) AS t(device, max_temp);
SELECT r.device, r.temp FROM readings r JOIN devices d USING (device) WHERE r.temp > d.max_temp ORDER BY r.temp;
```

**Result:** a 30 and a 50

**Python: late arrival policy (simulation)**

```python
tolerance = 5
events = [(10, 11), (10, 14), (10, 18)]

def adjust(event_minute, arrival_minute):
    return event_minute if arrival_minute - event_minute <= tolerance else arrival_minute - tolerance

print([adjust(*e) for e in events])
```

**Output:** [10, 10, 13]. The last event is too late, so its time is moved.

**Stream Analytics query**

```text
SELECT DeviceId, AVG(Temp) AS AvgTemp, System.Timestamp() AS WindowEnd
INTO lake
FROM sensors TIMESTAMP BY EventTime
GROUP BY DeviceId, TumblingWindow(minute, 5)
```

## Common Pitfalls

- Using arrival time by accident
- Output that is not idempotent
- Input partitions that do not match the output, so it cannot run in parallel
- Testing only with perfect data

## Interview Questions

**1. Event time or arrival time?**

Event time with TIMESTAMP BY for correct results. Arrival time only for measuring the system.

**2. Stream Analytics or Spark?**

Stream Analytics for simpler SQL with little operation. Spark for complex logic, libraries and lakehouse tables.

**3. How do you handle late events?**

Set tolerance from measured delay and correct later data in a batch step.

## Interview Answers in Depth

**Dashboards show lower totals than the batch report. Why?**

**Strong answer:** Late events dropped, arrival time used, deserialization errors, time zone of the window, or restart with a gap. I compare counts by hour, raise tolerance, send bad events aside, and let a batch job correct the final numbers.

**Trap:** assuming the batch report is wrong.

**Stream Analytics or Spark Structured Streaming?**

**Strong answer:** Stream Analytics for SQL logic with small operations work. Spark for code, machine learning, big state and Delta merges. Cost and skills decide between, and I would compare Fabric Eventstream for new Fabric work.

**Is output exactly once?**

**Strong answer:** It depends on the output. I design idempotent targets so a duplicate is harmless.

**Follow-up: how for SQL?** A unique key for window and device and an upsert.

## Links

- Windowing: Tumbling, Sliding, Session
- Event Time, Processing Time and Watermarks
