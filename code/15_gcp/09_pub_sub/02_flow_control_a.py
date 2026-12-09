# Pub/Sub: Flow control against the deadline

def max_outstanding(deadline_s, seconds_each, workers, margin=0.5):
    return int(deadline_s * margin / seconds_each * workers)

print(max_outstanding(60, 2, 10), 1000 * 2 / 10, "seconds for 1000 messages")

# Output: 150 200.0 seconds for 1000 messages. Holding 1,000 messages would pass the 60-second deadline unless leases are extended.
