# RDS and Aurora: Python: calculate recovery exposure

backup_interval, log_delay = 24 * 60, 5
print(backup_interval, min(backup_interval, log_delay))

# Output: 1440 minutes without suitable log recovery, compared with 5 in this example
