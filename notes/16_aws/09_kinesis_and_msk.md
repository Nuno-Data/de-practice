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

## Links

- Kafka Architecture: Brokers, Topics, Partitions
- Pub/Sub
