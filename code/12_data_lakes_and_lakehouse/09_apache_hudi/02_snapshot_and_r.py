# Apache Hudi: Snapshot and read-optimized

base = {1: 10, 2: 20}
log = [(2, 25), (3, 30), (1, None)]

def snapshot(base, log):
    result = dict(base)
    for key, value in log:
        if value is None:
            result.pop(key, None)
        else:
            result[key] = value
    return result

print(snapshot(base, log), base)

# Output: {2: 25, 3: 30} {1: 10, 2: 20}. The read-optimized view stays old until compaction.
