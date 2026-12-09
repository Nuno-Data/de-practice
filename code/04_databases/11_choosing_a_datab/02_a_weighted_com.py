# Choosing a Database: A weighted comparison, with a veto

weights = {"fit": 5, "operate": 3, "cost": 2}
options = {
    "PostgreSQL": {"fit": 4, "operate": 5, "cost": 4, "meets_rpo": True},
    "KV store": {"fit": 2, "operate": 4, "cost": 5, "meets_rpo": True},
    "New engine": {"fit": 5, "operate": 5, "cost": 5, "meets_rpo": False},
}
scores = {n: sum(weights[k] * o[k] for k in weights) for n, o in options.items() if o["meets_rpo"]}
print(scores, max(scores, key=scores.get))

# Output: {'PostgreSQL': 43, 'KV store': 32} PostgreSQL. The engine with the best marks is excluded because it fails a must.
