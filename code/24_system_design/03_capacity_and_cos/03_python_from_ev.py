# Capacity and Cost Estimation: Python: from events to storage

events_per_day = 500_000_000
event_kb = 1.0
avg_eps = events_per_day / 86_400
peak_eps = avg_eps * 5
raw_tb_day = events_per_day * event_kb / 1024**3
parquet_tb_year = raw_tb_day / 6 * 365
print(round(avg_eps), round(peak_eps), round(raw_tb_day, 2), round(parquet_tb_year, 1))

# Output: 5787 28935 0.47 28.3. About 6,000 events per second on average, 29,000 at peak, half a terabyte raw per day, about 28 TB of Parquet per year.
