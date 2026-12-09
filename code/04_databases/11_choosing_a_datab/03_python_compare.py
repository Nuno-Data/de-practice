# Choosing a Database: Python: compare choices with weighted criteria

weights = {"transactions": 5, "flexible_queries": 4, "low_operations": 3}
scores = {
    "managed PostgreSQL": {"transactions": 5, "flexible_queries": 5, "low_operations": 4},
    "key-value": {"transactions": 3, "flexible_queries": 1, "low_operations": 5},
}
for name, values in scores.items():
    print(name, sum(weights[k] * values[k] for k in weights))

# Output: managed PostgreSQL 57, then key-value 34. Scores support a discussion but do not replace testing.
