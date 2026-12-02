# Stream Processing: Kafka Streams, Flink, Spark: Python: stateless processing

events = [{"total": 20}, {"total": -1}, {"total": 30}]
print([event["total"] * 2 for event in events if event["total"] >= 0])

# Output: [40, 60]
