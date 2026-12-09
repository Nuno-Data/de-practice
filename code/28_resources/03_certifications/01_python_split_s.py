# Certifications: Python: split study hours by exam domain weights

weights = {"ingestion and transformation": 34, "data store management": 26, "operations and support": 22, "security and governance": 18}
hours = 60
plan = {d: round(hours * w / 100) for d, w in weights.items()}
print(plan, sum(plan.values()))

# Output: {'ingestion and transformation': 20, 'data store management': 16, 'operations and support': 13, 'security and governance': 11} 60. Weights shaped like the DEA-C01 guide; check the current guide for the exact numbers.
