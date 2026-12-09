# Batch vs Streaming: How long does recovery take?

def recovery_hours(arrival, capacity, outage_hours):
    return round(arrival * outage_hours / (capacity - arrival), 1)

print(recovery_hours(1000, 1500, 2), recovery_hours(1000, 1100, 2))

# Output: 4.0 20.0
