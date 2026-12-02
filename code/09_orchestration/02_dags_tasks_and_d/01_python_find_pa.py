# DAGs, Tasks and Dependencies: Python: find parallel waves

from graphlib import TopologicalSorter

graph = {"orders": {"start"}, "customers": {"start"}, "join": {"orders", "customers"}}
sorter = TopologicalSorter(graph)
sorter.prepare()
while sorter.is_active():
    ready = sorted(sorter.get_ready())
    print(ready)
    sorter.done(*ready)

# Output: start, then customers and orders, then join
