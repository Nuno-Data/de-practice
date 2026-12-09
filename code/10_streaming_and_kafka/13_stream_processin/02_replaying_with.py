# Stream Processing: Kafka Streams, Flink, Spark: Replaying with current reference data changes the past

history = [(0, "Porto"), (100, "Lisbon")]

def city_at(t):
    return [c for since, c in history if since <= t][-1]

events = [50, 150]
print([city_at(t) for t in events], [history[-1][1] for _ in events])

# Output: ['Porto', 'Lisbon'] ['Lisbon', 'Lisbon']. The temporal join is reproducible, the current lookup is not.
