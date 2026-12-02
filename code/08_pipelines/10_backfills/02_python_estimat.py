# Backfills: Python: estimate time and cost

partitions, minutes_each, workers, cost_per_worker_hour = 365, 6, 5, 2
hours = partitions * minutes_each / workers / 60
print(round(hours, 1), round(hours * workers * cost_per_worker_hour, 2))

# Output: 7.3 hours and 73.0 in the example currency, before retries and overhead
