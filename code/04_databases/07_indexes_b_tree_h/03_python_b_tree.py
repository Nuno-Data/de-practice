# Indexes: B-Tree, Hash, LSM: Python: B-tree idea with binary search

from bisect import bisect_left, bisect_right

keys = [10, 20, 30, 40, 50]
print(keys[bisect_left(keys, 20):bisect_right(keys, 40)])

# Output: [20, 30, 40]
