# Continuous Delivery and Deployment: Pipeline stages give increasing confidence

stages = [("commit", 5, 0.60), ("acceptance", 25, 0.30), ("staging verify", 15, 0.08)]
caught, minutes = 0.0, 0
for name, mins, share in stages:
    minutes += mins
    caught += share
    print(name, minutes, round(caught, 2))

# Output: commit 5 0.6, acceptance 30 0.9, staging verify 45 0.98. Illustrative shares of problems caught: early stages are cheap and catch most.
