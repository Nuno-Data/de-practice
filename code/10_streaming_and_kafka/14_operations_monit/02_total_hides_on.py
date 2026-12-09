# Operations, Monitoring and Consumer Lag: Total hides one partition

lag = {0: 120, 1: 95, 2: 998_000, 3: 110}
total = sum(lag.values())
print(total, max(lag, key=lag.get), round(max(lag.values()) / total, 3))

# Output: 998325 2 1.0. Practically all the lag is in partition 2.
