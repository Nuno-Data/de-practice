# Query Engines: Trino, Athena, Spark: Python: estimate pruning benefit

files = [(0, 100, 128), (101, 200, 128), (201, 300, 128), (301, 400, 128)]
selected = [size for low, high, size in files if high >= 150 and low <= 180]
print(sum(selected), sum(size for _, _, size in files))

# Output: 128 512 MB
