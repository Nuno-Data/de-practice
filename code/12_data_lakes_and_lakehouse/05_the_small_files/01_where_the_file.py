# The Small Files Problem and Compaction: Where the files come from

def per_day(trigger_min, partitions, tasks, gb):
    files = 1440 // trigger_min * partitions * tasks
    return files, round(gb * 1e6 / files, 1)

print(per_day(1, 20, 10, 10), per_day(10, 20, 1, 10))

# Output: (288000, 34.7) (2880, 3472.2). Files per day and average KB.
