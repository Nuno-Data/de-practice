# Kafka Connect: Deterministic file names make a repeat harmless

storage = {}

def flush(topic, partition, start, rows):
    storage[f"{topic}/{partition}/{start:010d}.json"] = rows

flush("orders", 0, 100, ["a", "b"])
flush("orders", 0, 100, ["a", "b"])
flush("orders", 0, 102, ["c"])
print(len(storage), sum(len(r) for r in storage.values()))

# Output: 2 3. The repeated flush after a crash replaced the same file.
