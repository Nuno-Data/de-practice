# Row vs Columnar Storage: Python: skip blocks with statistics

blocks = [{"min": 1, "max": 100}, {"min": 101, "max": 200}, {"min": 201, "max": 300}]
wanted = 150
print([i for i, b in enumerate(blocks) if b["min"] <= wanted <= b["max"]])

# Output: [1]. Two of three blocks can be skipped.
