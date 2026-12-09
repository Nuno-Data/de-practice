# Offsets and Rebalancing: Python: compare eager and minimal movement

before = {"c1": {0, 1}, "c2": {2, 3}}
after = {"c1": {0, 1}, "c2": {2}, "c3": {3}}
moved = {p for old, parts in before.items() for p in parts if p not in after.get(old, set())}
print(sorted(moved))

# Output: [3]
