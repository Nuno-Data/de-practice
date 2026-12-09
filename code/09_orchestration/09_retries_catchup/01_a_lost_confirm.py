# Retries, Catchup and Backfills: A lost confirmation, twice

def run(write, attempts=2):
    for attempt in range(attempts):
        write()
        if attempt:
            return

appended = []
run(lambda: appended.extend([10, 20]))
partition = {}
run(lambda: partition.__setitem__("2026-01-01", [10, 20]))
print(sum(appended), sum(partition["2026-01-01"]))

# Output: 60 30. The append doubled the total, the partition replacement did not.
