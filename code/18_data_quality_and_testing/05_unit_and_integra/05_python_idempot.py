# Unit and Integration Testing for Pipelines: Python: idempotency test

target = {}

def load(rows):
    for r in rows:
        target[r["id"]] = r

batch = [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}]
load(batch)
load(batch)
print(len(target))

# Output: 2. Running twice gives the same result.
