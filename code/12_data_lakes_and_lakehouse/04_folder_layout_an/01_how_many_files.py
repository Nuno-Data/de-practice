# Folder Layout and Partitioning: How many files will a backfill make?

tasks, days, daily_gb = 200, 365, 2
without = tasks * days
file_mb = daily_gb * 1024 / tasks
print(without, round(file_mb, 1), days * 8, daily_gb * 1024 / 8)

# Output: 73000 10.2 2920 256.0. Without repartitioning there are 73,000 files of about 10 MB. With 8 files per day there are 2,920 of 256 MB.
