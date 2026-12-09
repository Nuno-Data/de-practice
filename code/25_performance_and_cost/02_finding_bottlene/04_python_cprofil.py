# Finding Bottlenecks: Python: cProfile finds the hot function

import cProfile, pstats, io

def parse(rows):
    return [r.split(",") for r in rows]

def slow_lookup(rows):
    keys = list(range(3000))
    found = 0
    for r in rows:
        if int(r[0]) in keys:
            found += 1
    return found

def job():
    rows = parse([f"{i},x" for i in range(3000)])
    return slow_lookup(rows)

pr = cProfile.Profile()
pr.enable()
job()
pr.disable()
s = io.StringIO()
stats = pstats.Stats(pr, stream=s)
top = max(stats.stats.items(), key=lambda kv: kv[1][2])
print(top[0][2])

# Output: slow_lookup. Sorted by own time (tottime), the hot function is slow_lookup, because each membership test scans a list (O(n)). Making keys a set fixes it. Sorted by cumulative time, the whole job would come first.
