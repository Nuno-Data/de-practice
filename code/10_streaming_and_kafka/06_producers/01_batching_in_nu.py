# Producers: Batching in numbers

def requests_per_second(rate, record_kb, batch_kb, linger_ms):
    fill = batch_kb / record_kb
    arrive = rate * linger_ms / 1000
    return round(rate / max(1, min(fill, arrive)))

print([requests_per_second(5000, 1, 64, ms) for ms in (0, 5, 20)])

# Output: [5000, 200, 78] requests per second in this simple model: waiting a little removes most of them.
