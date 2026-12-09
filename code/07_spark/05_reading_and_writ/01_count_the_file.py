# Reading and Writing Data: Count the files before you create them

tasks, dates = 200, 365
print(tasks * dates)
rows_mb_per_date, target_mb = 2_000, 256
print(-(-rows_mb_per_date // target_mb) * dates)

# Output: up to 73000 files without care, compared with about 2920 files near the target size.
