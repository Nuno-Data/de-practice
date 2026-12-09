# Capacity and Cost Estimation: Full estimate from business numbers

daily_users = 2_000_000
events_per_user = 40
event_bytes = 800
events_day = daily_users * events_per_user
peak_eps = events_day / 86_400 * 6
raw_gb_day = events_day * event_bytes / 1e9
stored_tb_3y = raw_gb_day / 8 * 365 * 3 / 1000
print(events_day, round(peak_eps), raw_gb_day, round(stored_tb_3y, 1))

# Output: 80000000 5556 64.0 8.8. 80 million events a day, about 5,600 per second at peak, 64 GB raw per day, under 9 TB of compressed storage over three years.
