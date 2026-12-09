# BigQuery Optimization and Cost: Daily table instead of repeated scans

raw_tb, reads, daily_gb = 1.0, 200, 2
before = raw_tb * reads
after = raw_tb + reads * daily_gb / 1000
print(before, round(after, 1), round(100 * (1 - after / before), 1), round((before - after) * 6.25, 2))

# Output: 200.0 1.4 99.3 1241.25. TB before and after, percent saved, and the daily saving at the illustrative 6.25 per TB.
