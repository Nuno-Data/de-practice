# Offsets and Rebalancing: Python: calculate lag

end = {0: 120, 1: 90}
committed = {0: 110, 1: 90}
lag = {partition: end[partition] - committed[partition] for partition in end}
print(lag, sum(lag.values()))

# Output: {0: 10, 1: 0} 10
