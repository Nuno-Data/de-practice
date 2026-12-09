# Retries, Catchup and Backfills: How long will it take?

runs, minutes = 730, 12
print([round(runs * minutes / p / 60, 1) for p in (1, 4, 8)])
print(sum(10 * 2 ** i for i in range(5)), "minutes of retry delays")

# Output: [146.0, 36.5, 18.2], then 310 minutes of retry delays
