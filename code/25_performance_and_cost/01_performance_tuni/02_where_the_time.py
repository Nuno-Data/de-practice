# Performance Tuning Method: Where the time limit is

shares = {"read": 0.15, "join": 0.55, "aggregate": 0.20, "write": 0.10}
best_if_join_free = 1 / (1 - shares["join"])
print(round(best_if_join_free, 2))

# Output: 2.22. Even a join that took no time at all would make the job only 2.2 times faster; to go further, other steps must change too.
