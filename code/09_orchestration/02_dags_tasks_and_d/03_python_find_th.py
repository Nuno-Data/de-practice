# DAGs, Tasks and Dependencies: Python: find the critical path

tasks = {"extract": (5, []), "orders": (10, ["extract"]), "customers": (3, ["extract"]), "publish": (2, ["orders", "customers"])}
finish = {}
for name, (minutes, parents) in tasks.items():
    finish[name] = minutes + max((finish[parent] for parent in parents), default=0)
print(finish["publish"])

# Output: 17 minutes when all independent work can run in parallel
