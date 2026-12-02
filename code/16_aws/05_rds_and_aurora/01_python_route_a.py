# RDS and Aurora: Python: route around stale replicas

replicas = {"r1": 12, "r2": 2}
fresh = [name for name, lag in replicas.items() if lag <= 5]
print(fresh[0] if fresh else "primary")

# Output: r2
