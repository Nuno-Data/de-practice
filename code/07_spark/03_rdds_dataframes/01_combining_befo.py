# RDDs, DataFrames and Datasets: Combining before moving

partitions = [["a"] * 1000 + ["b"] * 10, ["a"] * 1000 + ["b"] * 20]
moved_grouping = sum(len(p) for p in partitions)
moved_reducing = sum(len(set(p)) for p in partitions)
print(moved_grouping, moved_reducing)

# Output: 2030 values would move when grouping, and only 4 partial results when reducing.
