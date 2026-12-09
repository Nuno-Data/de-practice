# Windowing: Tumbling, Sliding, Session: Python: overlapping windows

def windows(time, size=10, step=5):
    start = time // step * step
    return sorted(s for s in range(start - size + step, start + 1, step) if s <= time < s + size)

print(windows(12))

# Output: [5, 10], so the event belongs to [5, 15) and [10, 20)
