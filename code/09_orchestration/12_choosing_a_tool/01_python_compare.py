# Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native: Python: compare with weighted criteria

weights = {"integrations": 4, "team_skill": 5, "low_operations": 3}
scores = {
    "managed Airflow": {"integrations": 5, "team_skill": 4, "low_operations": 3},
    "cloud scheduler": {"integrations": 2, "team_skill": 5, "low_operations": 5},
}
for name, values in scores.items():
    print(name, sum(weights[key] * values[key] for key in weights))

# Output: managed Airflow 49, then cloud scheduler 48. Close scores need a trial and discussion.
