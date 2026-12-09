# DAGs, Tasks and Dependencies: Python: detect a cycle

from graphlib import CycleError, TopologicalSorter

try:
    TopologicalSorter({"a": {"b"}, "b": {"a"}}).prepare()
except CycleError:
    print("cycle found")

# Output: cycle found
