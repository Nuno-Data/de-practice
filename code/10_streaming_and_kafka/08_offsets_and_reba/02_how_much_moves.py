# Offsets and Rebalancing: How much moves?

def moved(old, new):
    return sum(old[p] != new[p] for p in old)

old = {p: p % 3 for p in range(12)}
round_robin = {p: p % 4 for p in range(12)}
sticky = {p: (3 if p in (0, 1, 2) else old[p]) for p in range(12)}
print(moved(old, round_robin), moved(old, sticky))

# Output: 9 3. Both give three partitions to each of four members, but the sticky assignment moves only what is necessary.
