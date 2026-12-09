# Snowflake Essentials: Python: understand clone storage (simplified)

source = {"p1", "p2", "p3"}
clone = set(source)
shared_before = len(source | clone)
clone.remove("p3")
clone.add("p4")
print(shared_before, len(source | clone))

# Output: 3, then 4. A changed partition adds storage.
