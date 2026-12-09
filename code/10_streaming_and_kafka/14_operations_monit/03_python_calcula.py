# Operations, Monitoring and Consumer Lag: Python: calculate count and time lag

latest, committed = 1_200, 900
oldest_waiting, now = 1_000, 1_090
print(latest - committed, now - oldest_waiting)

# Output: 300 records and 90 seconds
