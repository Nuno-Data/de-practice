# Dynamic DAGs and Task Mapping: Stable order for a stable index

first, second = ["b.csv", "a.csv"], ["a.csv", "b.csv"]
print(first[0] == second[0], sorted(first)[0] == sorted(second)[0])

# Output: False True
