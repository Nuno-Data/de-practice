# Snapshots: What daily photographs miss

changes = [(8, 10), (11, 12), (15, 11), (30, 14)]
def at(hour):
    return [v for h, v in changes if h <= hour][-1]
seen = [at(h) for h in (9, 24, 33)]
print(seen, [v for _, v in changes])

# Output: [10, 11, 14] [10, 12, 11, 14]. The value 12 was never recorded.
