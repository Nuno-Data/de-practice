# Replication: Python: choose a sufficiently fresh replica

replicas = [{"name": "r1", "lag": 12}, {"name": "r2", "lag": 1}]
max_lag = 5
choices = [r["name"] for r in replicas if r["lag"] <= max_lag]
print(choices[0] if choices else "primary")

# Output: r2
