# Replication: The skipped rows

def extract(rows, low, high):
    return [r for r in rows if low < r <= high]

source = list(range(1, 61))
replica = [r for r in source if r <= 50]
wrong = extract(replica, 0, 60) + extract(source, 60, 120)
right = extract(replica, 0, 50) + extract(source, 50, 120)
print(len(wrong), len(right))

# Output: 50 60. With the clock as upper bound the last 10 rows are never read.
