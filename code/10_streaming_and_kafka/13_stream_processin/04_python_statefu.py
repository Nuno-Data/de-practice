# Stream Processing: Kafka Streams, Flink, Spark: Python: stateful aggregation with a checkpoint

import json

state, checkpoint = {"offset": 0, "totals": {}}, None
events = [("Porto", 20), ("Lisbon", 10), ("Porto", 30)]
for offset, (city, amount) in enumerate(events):
    state["totals"][city] = state["totals"].get(city, 0) + amount
    state["offset"] = offset + 1
    if offset == 1:
        checkpoint = json.dumps(state)
recovered = json.loads(checkpoint)
for city, amount in events[recovered["offset"]:]:
    recovered["totals"][city] = recovered["totals"].get(city, 0) + amount
print(recovered["totals"])

# Output: {'Porto': 50, 'Lisbon': 10}
