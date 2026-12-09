# Delta Lake on Databricks: Find wasteful merges in history metrics

history = [("merge", 100, 5000), ("merge", 80_000, 40), ("append", 10_000, 3)]
print([(op, files / rows) for op, rows, files in history if op == "merge" and files > rows])

# Output: [('merge', 50.0)]
