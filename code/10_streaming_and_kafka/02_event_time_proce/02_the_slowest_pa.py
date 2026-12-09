# Event Time, Processing Time and Watermarks: The slowest partition holds everything

def watermark(partitions, now, idle_after):
    active = [p["time"] for p in partitions if now - p["seen"] <= idle_after]
    return min(active) if active else None

partitions = [{"time": 100, "seen": 100}, {"time": 98, "seen": 99}, {"time": 20, "seen": 20}]
print(min(p["time"] for p in partitions), watermark(partitions, now=101, idle_after=30))

# Output: 20 98
