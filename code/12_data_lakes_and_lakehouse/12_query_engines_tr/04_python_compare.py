# Query Engines: Trino, Athena, Spark: Python: compare engines

weights = {"interactive": 5, "large_etl": 2, "low_operations": 4}
scores = {
    "serverless SQL": {"interactive": 4, "large_etl": 3, "low_operations": 5},
    "Spark cluster": {"interactive": 2, "large_etl": 5, "low_operations": 2},
}
print({name: sum(weights[key] * values[key] for key in weights) for name, values in scores.items()})

# Output: {'serverless SQL': 46, 'Spark cluster': 28} with these example priorities
