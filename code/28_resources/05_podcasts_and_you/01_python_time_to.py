# Podcasts and YouTube: Python: time to catch up on a backlog

backlog_minutes = [52, 47, 61, 38, 75, 44]
commute_minutes_per_day, speed = 40, 1.25
days = sum(backlog_minutes) / speed / commute_minutes_per_day
print(sum(backlog_minutes), round(days, 1))

# Output: 317 6.3. About five hours of episodes take six commuting days at 1.25 times speed.
