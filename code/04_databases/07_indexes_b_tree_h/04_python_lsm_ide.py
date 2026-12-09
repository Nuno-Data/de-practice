# Indexes: B-Tree, Hash, LSM: Python: LSM idea with memory and sorted runs

memory = {"b": 9}
runs = [{"a": 1, "b": 2}, {"a": 0, "c": 3}]
def get(key):
    for level in [memory, *runs]:
        if key in level:
            return level[key]
print(get("b"), get("a"), get("c"))

# Output: 9 1 3. Newer data is checked first.
