# Sources and Freshness: Limits from history

arrivals = sorted([48, 50, 52, 55, 55, 58, 60, 61, 63, 64, 66, 67, 68, 70, 70, 72, 75, 80, 95, 110])
p95 = arrivals[int(0.95 * len(arrivals)) - 1]
print(p95, max(arrivals), "warn", 2 * 60, "error", 4 * 60)

# Output: 95 110 warn 120 error 240
