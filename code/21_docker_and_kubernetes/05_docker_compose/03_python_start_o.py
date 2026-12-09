# Docker Compose: Python: start order from depends_on

from graphlib import TopologicalSorter

deps = {"etl": {"postgres", "kafka"}, "kafka": set(), "postgres": set(), "dashboard": {"etl"}}
print(list(TopologicalSorter(deps).static_order())[-2:])

# Output: ['etl', 'dashboard']. Databases start first, the job after them, the dashboard last.
