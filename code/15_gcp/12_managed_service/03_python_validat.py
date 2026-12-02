# Managed Service for Apache Airflow (formerly Cloud Composer) and Workflows: Python: validate dependencies

from graphlib import TopologicalSorter

print(list(TopologicalSorter({"load": {"extract"}, "check": {"load"}}).static_order()))

# Output: ['extract', 'load', 'check']
