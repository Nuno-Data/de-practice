# Replication: How much disk will the slot need?

mb_per_second, hours = 20, 60
print(mb_per_second * 3600 * hours / 1e6)

# Output: 4.32 TB of log after a weekend of 60 hours
