# What Orchestration Solves: Python: run dependencies in order

from graphlib import TopologicalSorter

dependencies = {"transform": {"extract"}, "check": {"transform"}, "publish": {"check"}}
print(list(TopologicalSorter(dependencies).static_order()))

# Output: ['extract', 'transform', 'check', 'publish']
