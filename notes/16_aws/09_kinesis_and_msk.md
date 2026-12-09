# Kinesis and MSK

## Summary

Kinesis provides AWS-native streams, while MSK provides **managed Kafka**. Choose from compatibility, scaling, operations and consumer needs.

## Key Concepts

| Service | Purpose |
|---|---|
| Kinesis Data Streams | Replayable AWS stream |
| Amazon Data Firehose | Managed delivery |
| MSK | Managed Kafka |
| Managed Service for Apache Flink | Stateful processing |

- The checked provisioned shard write limit was 1 MB or 1,000 records per second
- The checked maximum Kinesis retention was 365 days
- Plan for duplicates and uneven keys

## Deep Dive

**Decide by ecosystem and operation**

Kinesis Data Streams: native, simple start, IAM, integration with Lambda, Firehose and Flink. MSK: Kafka protocol, Connect, large ecosystem, compaction, consumer groups, portability. If the company has Kafka skills or tools, MSK. If small team entirely on AWS, Kinesis. If only delivery to S3 is required, Firehose alone.

**Shard arithmetic**

Write: 1 MB/s or 1,000 records/s per shard, whichever comes first. Read: 2 MB/s per shard shared, or per consumer with enhanced fan-out. 5,000 records/s of 0.5 KB: by bytes 2.5 MB/s needs 3 shards, by records 5 shards. So 5, plus margin for peaks. Both limits must be calculated: the record count is the one people forget. Aggregating records with the producer library solves it. On-demand mode scales automatically at a higher price per GB.

**Partition key**

Hash of the key chooses the shard. Order is per shard. A key with few values makes a hot shard: 30 percent of traffic from one customer. Random keys distribute and lose order per entity. Splitting a shard does not help when one key is too hot.

**Consumers**

KCL uses a DynamoDB table for leases and checkpoints. Lambda event source mapping: batch size, window, parallelization factor (keeps order per key), bisect on error, maximum retries and age, destination for failures. Without those settings a bad record blocks its shard until it expires, 24 hours by default. Practical gold for interviews.

**Iterator age**

GetRecords.IteratorAgeMilliseconds is the lag in time. Alert far below retention. Retention 24 hours by default up to 365 days.

**PutRecords partial failure**

The call returns success with some records failed. You must check FailedRecordCount and resend only those, with backoff. Resending everything creates duplicates. Retry after a timeout also duplicates, so consumers deduplicate.

**Firehose**

Buffers by size or time, converts to Parquet using a Glue schema, dynamic partitioning, Lambda transformation, delivers to S3, Redshift, Iceberg, OpenSearch and others. At least once. Small buffers make small files: 60 seconds with 5 MB/s over 50 partitions makes 6 MB files. Choose larger buffers.

**MSK choices**

Provisioned with standard or Express brokers, serverless with limits, MSK Connect for connectors, IAM authentication, tiered storage, replication between regions (MSK Replicator). You still design topics, partitions, schemas, quotas, and version upgrades. Managed is not operated by itself.

**Flink**

Managed Service for Apache Flink for windows, joins, state. Parallelism in KPUs, snapshots, savepoint at update. Watch checkpoint duration and state size.

**Costs**

Kinesis: shard hours, PUT payload units of 25 KB (a 1 KB record costs one unit, as does a 25 KB record), fan-out, extended retention. MSK: broker hours, storage, cross-AZ. Calculate for your pattern.

**Two limits decide the shards**

```python
import math

def shards(records_s, kb, margin=1.25):
    by_bytes = records_s * kb / 1024
    by_count = records_s / 1000
    return math.ceil(by_bytes), math.ceil(by_count), math.ceil(max(by_bytes, by_count) * margin)

print(shards(5000, 0.5), shards(800, 10))
```

**Output:** (3, 5, 7) (8, 1, 10). By bytes, by count, and with a margin.

**Resend only failed records**

```python
def put(records, fail):
    return [r for r in records if r in fail]

sent = []
batch, fail = ["a", "b", "c"], {"b"}
failed = put(batch, fail)
sent += [r for r in batch if r not in failed]
sent += failed
naive = ["a", "c"] + batch
print(sorted(sent), len(naive) - len(set(naive)))
```

**Output:** ['a', 'b', 'c'] 2. Resending the whole batch creates two duplicates.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Native stream | Kinesis | Pub/Sub |
| Kafka | MSK | Managed Service for Apache Kafka |
| Processing | Managed Service for Apache Flink | Dataflow |

## Examples

**Python: estimate provisioned shards**

```python
import math

records, average_kb = 8000, 0.5
megabytes = records * average_kb / 1000
print(max(math.ceil(records / 1000), math.ceil(megabytes)))
```

**Output:** 8 before headroom and hot-key effects

**Python: find a hot shard**

```python
import zlib

keys = ["popular"] * 80 + [f"k{number}" for number in range(20)]
counts = [0] * 4
for key in keys:
    counts[zlib.crc32(key.encode()) % 4] += 1
print(max(counts) >= 80)
```

**Output:** True

**Python: consumer checkpoint**

```python
records, checkpoint = [(10, "a"), (11, "b"), (12, "c")], 11
print([value for sequence, value in records if sequence > checkpoint])
```

**Output:** ['c']

**boto3: put records and retry failures**

```text
import boto3

client = boto3.client("kinesis")
response = client.put_records(
    StreamName="orders",
    Records=[{"Data": b'{"event_id":"e1"}', "PartitionKey": "customer-7"}],
)
print(response["FailedRecordCount"])
```

## Common Pitfalls

- Assuming a successful batch call means every record succeeded
- Using one hot partition key
- Letting retention expire during an outage

## Interview Questions

**1. Kinesis or MSK?**

Kinesis suits AWS-native streaming. MSK suits Kafka compatibility.

**2. What is Firehose for?**

Managed delivery to supported destinations.

**3. How do you handle partial batch failure?**

Retry only failed records with suitable backoff.

## Interview Answers in Depth

**Kinesis or MSK?**

**Strong answer:** Kinesis for AWS-native simplicity, MSK for Kafka compatibility, ecosystem and control. I compare throughput, consumers, retention, order, team skill and cost, and check whether Firehose or EventBridge would be enough.

**Trap:** choosing a stream if a queue is needed.

**A Lambda consumer stopped advancing on one shard. Why?**

**Strong answer:** A poison record retried until expiry. I set bisect, maximum attempts and age, partial batch response, and a failure destination. I replay after the fix.

**Follow-up: and the other shards?** They continue, so totals look fine, therefore I watch iterator age per shard.

**How do you handle duplicates?**

**Strong answer:** Producer retries and consumer restarts both make them. Event ID, idempotent sink (merge, conditional write), deduplication window if memory permits, and a count reconciliation.

## Links

- Kafka Architecture: Brokers, Topics, Partitions
- Pub/Sub
