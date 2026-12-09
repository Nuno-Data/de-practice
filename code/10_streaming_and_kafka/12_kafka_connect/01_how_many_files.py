# Kafka Connect: How many files?

def files_per_day(partitions, flush_minutes):
    return partitions * 24 * 60 // flush_minutes

print(files_per_day(50, 1), files_per_day(50, 15), files_per_day(12, 15))

# Output: 72000 4800 1152
