# Python Coding Questions: Strong answer: Sort by start, then extend the last interval or append a new one; O(n log n).

def merge(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out

print(merge([(9, 12), (1, 3), (2, 6), (8, 10), (15, 18)]))

# Output: [[1, 6], [8, 12], [15, 18]]
