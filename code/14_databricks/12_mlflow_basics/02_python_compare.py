# MLflow Basics: Python: compare eligible runs

runs = [{"id": "r1", "mae": 4, "safe": True}, {"id": "r2", "mae": 3, "safe": False}, {"id": "r3", "mae": 3.5, "safe": True}]
print(min((run for run in runs if run["safe"]), key=lambda run: run["mae"])["id"])

# Output: r3
