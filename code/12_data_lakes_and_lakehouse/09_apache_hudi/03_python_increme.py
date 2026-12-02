# Apache Hudi: Python: incremental read by commit (simulation)

timeline = [(10, {"id": 1}), (20, {"id": 2}), (30, {"id": 3})]
print([row["id"] for commit, row in timeline if commit > 10])

# Output: [2, 3]
