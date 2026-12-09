# Rollbacks and Deployment Strategies: Canary analysis

from statistics import mean

baseline = [0.010, 0.012, 0.011, 0.009]
canary = [0.011, 0.010, 0.013, 0.012]
ratio = mean(canary) / mean(baseline)
print(round(ratio, 2), "promote" if ratio < 1.2 else "rollback")

# Output: 1.1 promote. Error rate within 20 percent of the baseline.
