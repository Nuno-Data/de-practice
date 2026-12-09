# Jobs and Workflows: Python: task order

from graphlib import TopologicalSorter

tasks = {"clean": {"ingest"}, "quality": {"clean"}, "publish": {"quality"}}
print(list(TopologicalSorter(tasks).static_order()))

# Output: ['ingest', 'clean', 'quality', 'publish']
