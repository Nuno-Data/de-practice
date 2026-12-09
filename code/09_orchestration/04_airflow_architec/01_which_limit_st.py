# Airflow Architecture: Which limit stops the task?

def blocked_by(limits, used):
    return [name for name, limit in limits.items() if used[name] >= limit]

limits = {"worker_slots": 64, "pool_warehouse": 8, "dag_active_tasks": 16}
used = {"worker_slots": 20, "pool_warehouse": 8, "dag_active_tasks": 9}
print(blocked_by(limits, used))

# Output: ['pool_warehouse']. Adding workers would change nothing.
