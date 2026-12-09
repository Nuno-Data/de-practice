# Object Storage Basics: Why tiny objects are slow

def wait_seconds(objects, latency_ms, parallel):
    return objects * latency_ms / 1000 / parallel

print(wait_seconds(100_000, 30, 50), wait_seconds(8, 30, 50))

# Output: 60.0 0.0048
