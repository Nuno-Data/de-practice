# Dynamic DAGs and Task Mapping: Python: turn configuration into work

configurations = [{"name": "orders", "enabled": True}, {"name": "old", "enabled": False}, {"name": "customers", "enabled": True}]
jobs = sorted(item["name"] for item in configurations if item["enabled"])
print(jobs)

# Output: ['customers', 'orders']
