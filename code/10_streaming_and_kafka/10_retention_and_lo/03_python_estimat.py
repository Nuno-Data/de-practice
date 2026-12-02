# Retention and Log Compaction: Python: estimate stored data

mb_per_second, days, replicas = 2, 7, 3
terabytes = mb_per_second * 86_400 * days * replicas / 1_000_000
print(round(terabytes, 2))

# Output: 3.63 TB before compression and overhead
