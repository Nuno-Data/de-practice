# Streaming Fundamentals: Sizing

events, kb = 50_000_000, 1
per_second = events / 86_400
print(round(per_second), round(per_second * 5), round(events * kb / 1e6), round(events * kb * 3 * 7 / 1e9, 2))

# Output: 579 2894 50 1.05. Average, peak, GB per day and TB stored.
