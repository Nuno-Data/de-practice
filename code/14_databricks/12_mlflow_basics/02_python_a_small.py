# MLflow Basics: Python: a small experiment record (simulation)

import hashlib, json

data = [(1, 2), (2, 4), (3, 6)]
slope = sum(y / x for x, y in data) / len(data)
error = sum(abs(y - slope * x) for x, y in data) / len(data)
record = {"data_hash": hashlib.sha256(json.dumps(data).encode()).hexdigest()[:8], "slope": slope, "mae": error}
print(len(record["data_hash"]), record["slope"], record["mae"])

# Output: 8 2.0 0.0
