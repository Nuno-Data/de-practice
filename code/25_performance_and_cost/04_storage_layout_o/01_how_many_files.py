# Storage Layout Optimization: How many files a streaming job creates

writers, triggers_per_hour, hours = 20, 60, 24
files_per_day = writers * triggers_per_hour * hours
mb_per_day = 30_000
print(files_per_day, round(mb_per_day / files_per_day, 1))

# Output: 28800 1.0. One-minute triggers with 20 writers create about 29,000 files of 1 MB per day: compaction is required.
