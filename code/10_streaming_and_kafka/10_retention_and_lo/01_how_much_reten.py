# Retention and Log Compaction: How much retention do we need?

def needed_hours(outage, fix, speedup):
    backlog = outage + fix
    return round(backlog + backlog / (speedup - 1), 1)

print(needed_hours(48, 4, 2), needed_hours(48, 4, 5))

# Output: 104.0 65.0. A conservative estimate: outage, repair and catching up at 2 or 5 times the arrival speed.
