# Rollbacks and Deployment Strategies: Python: rollback is not enough for data

written = {"2026-12-03": "bad", "2026-12-04": "bad", "2026-12-02": "good"}
print(sorted(d for d, state in written.items() if state == "bad"))

# Output: ['2026-12-03', '2026-12-04']. After rolling back code, these partitions must be rebuilt.
