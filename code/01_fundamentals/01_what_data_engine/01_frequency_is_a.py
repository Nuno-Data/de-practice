# What Data Engineers Do: Frequency is a cost decision

def yearly(cost_per_run, runs_per_day):
    return cost_per_run * runs_per_day * 365

print(yearly(40, 24), yearly(40, 1))

# Output: 350400 14600
