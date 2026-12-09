# The Data Engineering Lifecycle: Capacity in four lines

events, kb, peak = 5_000_000, 1, 10
gb_day = events * kb / 1_000_000
print(gb_day, round(gb_day * 365 / 1000, 1))
per_second = events / 86_400
print(round(per_second), round(per_second * peak))

# Output: 5.0 GB per day and 1.8 TB per year, then 58 events per second and 579 at peak
