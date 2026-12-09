# Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows: Sensors can block everything

slots, waiting_sensors, ready_tasks = 16, 50, 10
blocked = max(0, slots - waiting_sensors)
deferrable = min(ready_tasks, slots)
print(blocked, deferrable)

# Output: 0 10. Tasks that can start with ordinary sensors, and with deferrable ones.
