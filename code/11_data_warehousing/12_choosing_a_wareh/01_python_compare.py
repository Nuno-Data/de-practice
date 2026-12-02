# Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric: Python: compare with weighted criteria

weights = {"skill": 5, "integration": 4, "low_operations": 3}
scores = {
    "warehouse A": {"skill": 5, "integration": 3, "low_operations": 4},
    "warehouse B": {"skill": 2, "integration": 5, "low_operations": 5},
}
for name, values in scores.items():
    print(name, sum(weights[key] * values[key] for key in weights))

# Output: A scores 49 and B scores 45.
