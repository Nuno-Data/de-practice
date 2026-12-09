# System Design Questions: Python: the estimate said out loud

users, events_per_user, kb = 10_000_000, 50, 1.0
per_day = users * events_per_user
avg = per_day / 86_400
raw_tb = per_day * kb / 1024**3
print(per_day, round(avg), round(avg * 5), round(raw_tb, 2), round(raw_tb / 6 * 365, 1))

# Output: 500000000 5787 28935 0.47 28.3. About 6,000 events per second, 29,000 at peak, half a terabyte a day, about 28 TB of Parquet a year with 6 times compression.
