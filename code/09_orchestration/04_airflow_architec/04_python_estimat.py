# Airflow Architecture: Python: estimate simultaneous tasks

limits = {"worker_slots": 32, "global_parallelism": 24, "pool_slots": 8}
print(min(limits.values()))

# Output: 8 for tasks using that pool, before DAG and task limits
